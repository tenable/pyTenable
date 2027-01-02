"""
Hosts
=====

The following methods allow for interaction with the Tenable Security Center
:sc-api:`Hosts <Hosts.htm>` API. These items are typically seen under the
**Hosts** section of Tenable Security Center.

Methods available on ``sc.hosts``:

.. rst-class:: hide-signature
.. autoclass:: HostsAPI
    :members:
"""

from typing import Dict, List, Literal, Optional, Tuple, Union

from .base import SCEndpoint, SCResultsIterator


class HostsResultsIterator(SCResultsIterator):
    pass


class HostsAPI(SCEndpoint):
    _path = 'hosts'
    _box = True

    def list(
        self,
        fields: Optional[List[str]] = None,
        limit: int = 10000,
        offset: int = 0,
        pages: Optional[int] = None,
        pagination: bool = True,
        return_json: bool = False,
    ) -> Union[HostsResultsIterator, Dict]:
        """
        Retrieve the list of hosts from the system.

        Args:
            fields (list[str], optional):
                What fields should be returned in the response.
            limit (int, optional):
                Maximum number of hosts per page. Defaults to 10000.
            offset (int, optional):
                Index of the first host to return. Defaults to 0.
            pages (int, optional):
                The maximum number of pages to return for the iterator.
            pagination (bool, optional):
                Whether to enable pagination. Defaults to True.
            return_json (bool, False):
                Should we return the json response instead of an iterator?

        Response:
            The response will be either the HostsResultsIterator to handle
            pagination of the data (preferred) or the raw response from the
            API (if return_json is set to `True`).

        Examples:
            >>> for host in sc.hosts.list():
            ...     print(host)
        """
        if not fields:
            fields = [
                'id',
                'uuid',
                'tenableUUID',
                'name',
                'ipAddress',
                'os',
                'firstSeen',
                'lastSeen',
                'macAddress',
                'source',
                'repID',
                'netBios',
                'netBiosWorkgroup',
                'createdTime',
                'modifiedTime',
                'acr',
                'aes',
            ]
        params = {
            'fields': ','.join(fields),
            'limit': limit,
            'startOffset': offset,
            'endOffset': limit + offset,
            'pagination': str(pagination).lower(),
        }
        if return_json:
            return self._get(params=params).response
        return HostsResultsIterator(
            self._api,
            _resource='hosts',
            _query=params,
            _limit=limit,
            _offset=offset,
            _pages_total=pages,
        )

    def search(
        self,
        *filters: Tuple[str, str, str],
        filter_type: Literal['and', 'or'] = 'and',
        fields: Optional[List[str]] = None,
        limit: int = 10000,
        offset: int = 0,
        pages: Optional[int] = None,
        pagination: bool = True,
        return_json: bool = False,
    ) -> Union[HostsResultsIterator, Dict]:
        """
        Retrieve the list of hosts from the system.

        Args:
            *filters (tuple[str, str, str]):
                Pass each (property, operator, value) tuple as a separate
                positional argument.
            filter_type (Literal['and', 'or'], optional):
                The filtering boolean logic to use for multiple filters.  If left
                unspecified it defaults to `and`.
            fields (list[str], optional):
                What fields should be returned in the response.
            limit (int, optional):
                Maximum number of hosts per page. Defaults to 10000.
            offset (int, optional):
                Index of the first host to return. Defaults to 0.
            pages (int, optional):
                The maximum number of pages to return for the iterator.
            pagination (bool, optional):
                Whether to enable pagination. Defaults to True.
            return_json (bool, False):
                Should we return the json response instead of an iterator?

        Response:
            The response will be either the HostsResultsIterator to handle
            pagination of the data (preferred) or the raw response from the
            API (if return_json is set to `True`).

        Examples:

            >>> for host in sc.hosts.search(('ip', 'eq', '192.0.2.1')):
            ...     print(host)
        """
        if not fields:
            fields = [
                'id',
                'uuid',
                'tenableUUID',
                'name',
                'ipAddress',
                'os',
                'firstSeen',
                'lastSeen',
                'macAddress',
                'source',
                'repID',
                'netBios',
                'netBiosWorkgroup',
                'createdTime',
                'modifiedTime',
                'acr',
                'aes',
            ]

        params = {
            'fields': ','.join(fields),
            'limit': limit,
            'startOffset': offset,
            'endOffset': limit + offset,
            'pagination': str(pagination).lower(),
        }
        payload = {
            'filters': {
                filter_type: [
                    {'property': p, 'operator': o, 'value': v} for p, o, v in filters
                ]
            }
        }
        if return_json:
            return self._post('search', params=params, json=payload).response
        return HostsResultsIterator(
            self._api,
            _method='POST',
            _resource='hosts/search',
            _body=payload,
            _query=params,
            _limit=limit,
            _offset=offset,
            _pages_total=pages,
        )

    def update_acr(
        self,
        host_uuid: str,
        reasoning: Optional[List[int]] = None,
        score: Optional[int] = None,
        notes: Optional[str] = None,
        overwritten: bool = True,
    ) -> Dict:
        """
        Override the Asset Criticality Rating (ACR) score and the reasons for the
        specified host.

        Args:
            host_uuid (str): The Host UUID to modify
            reasoning (list[int], optional):
                IDs of the reasons for changing the score.
            score (int, optional):
                The updated ACR score
            notes (str, optional):
                Notes detailing why the score was changed
            overwritten (bool):
                Should we use the overwritten score or the default one?

        Returns:
            The updated host object.

        Example:
            >>> sc.hosts.update_acr(
            ...     host_uuid='12345678-1234-4123-8123-123456789012',
            ...     score=7,
            ...     reasoning=[4],
            ...     notes='Why we changed this score...',
            ... )
        """
        payload = {'overwritten': str(overwritten).lower()}
        if reasoning:
            payload['reasoning'] = [{'id': x} for x in reasoning]
        if score:
            payload['overwrittenScore'] = score
        if notes:
            payload['notes'] = notes
        return self._patch(f'{host_uuid}/acr', json=payload).response
