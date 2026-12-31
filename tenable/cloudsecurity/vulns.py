"""
Vulns
=====

The following methods leverage stored queries relating to vulnerability metadata within
Cloud Security.

.. rst-class:: hide-signature
.. autoclass:: VulnsAPI
    :members:


.. autoclass:: CloudSecurityVulnIterator
    :members:
"""
from tenable.base.graphql import GraphQLEndpoint, GraphQLIterator


class VulnsAPI(GraphQLEndpoint):
    def virtualmachines(self, page_size: int = 10):
        """
        Requests virtual machine vulnerability metadata.

        Args:
            page_size (int, optional):
                How many items should be returned per page?

        Returns:
            An iterable is returned that handles paging of the data.

        Example:
            >>> for vuln in cloudsecurity.vulns.virtualmachines():
            ...     print(vuln)
        """
        return self._query(
            stored_file='vulns-virtualmachine.graphql',
            iterator=CloudSecurityVulnIterator,
            graphql_model='VirtualMachines',
            limit=page_size
        )

    def containerimages(self, page_size: int = 10):
        """
        Requests container image vulnerability metadata.

        Args:
            page_size (int, optional):
                How many items should be returned per page?

        Returns:
            An iterable is returned that handles paging of the data.

        Example:
            >>> for vuln in cloudsecurity.vulns.containerimages():
            ...     print(vuln)
        """
        return self._query(
            stored_file='vulns-containerimage.graphql',
            iterator=CloudSecurityVulnIterator,
            graphql_model='ContainerImages',
            limit=page_size
        )


class CloudSecurityVulnIterator(GraphQLIterator):
    def _transform(self, data):
        """
        Flattens the assets in the page into one item for each vulnerability.
        """
        return [
            {
                'Asset': {k: v for k, v in asset.items() if k != 'Software'},
                'Software': {
                    k: v for k, v in software.items() if k != 'Vulnerabilities'
                },
                'Vulnerability': vulnerability,
            }
            for asset in super()._transform(data)
            for software in asset['Software'] or []
            for vulnerability in software['Vulnerabilities'] or []
        ]

    def _get_page(self):
        """
        Fetches the next page of data that has at least one vulnerability.  A
        page of assets without any vulnerabilities isn't the end of the data.
        """
        super()._get_page()
        while not self.page and self.next_token:
            super()._get_page()
