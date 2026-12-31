import json

import pytest
import responses

from tenable.cloudsecurity import CloudSecurity


@pytest.fixture
def tcs():
    return CloudSecurity(
        url='https://nourl', api_key='something', schema_validation=False
    )


def asset(name, *software):
    """
    Builds an asset.  Each software argument is the list of its CVE names.
    """
    return {
        'Name': name,
        'Software': [
            {
                'Name': f'{name}-sw{idx}',
                'Vulnerabilities': [{'Id': cve} for cve in cves],
            }
            for idx, cves in enumerate(software)
        ],
    }


def add_pages(model, *pages):
    """
    Serves the pages of assets, using the page number as the cursor.
    """

    def callback(request):
        cursor = json.loads(request.body)['variables'].get('startAt')
        num = int(cursor or 0)
        more = num + 1 < len(pages)
        info = {'hasNextPage': more, 'endCursor': str(num + 1) if more else None}
        body = {'data': {model: {'pageInfo': info, 'nodes': pages[num]}}}
        return 200, {}, json.dumps(body)

    responses.add_callback(
        responses.POST,
        'https://nourl/api/graph',
        callback=callback,
        content_type='application/json',
    )


def names(items):
    return [
        (i['Asset']['Name'], i['Software']['Name'], i['Vulnerability']['Id'])
        for i in items
    ]


@responses.activate
@pytest.mark.parametrize(
    'method, model',
    [('virtualmachines', 'VirtualMachines'), ('containerimages', 'ContainerImages')],
)
def test_every_vulnerability_is_returned(tcs, method, model):
    add_pages(
        model,
        [asset('a', ['1', '2', '3'], ['4']), asset('b', ['1'])],
        [asset('c', ['5', '6'])],
    )
    items = list(getattr(tcs.vulns, method)())
    assert names(items) == [
        ('a', 'a-sw0', '1'),
        ('a', 'a-sw0', '2'),
        ('a', 'a-sw0', '3'),
        ('a', 'a-sw1', '4'),
        ('b', 'b-sw0', '1'),
        ('c', 'c-sw0', '5'),
        ('c', 'c-sw0', '6'),
    ]
    assert items[0] == {
        'Asset': {'Name': 'a'},
        'Software': {'Name': 'a-sw0'},
        'Vulnerability': {'Id': '1'},
    }
    assert len(responses.calls) == 2


@responses.activate
def test_assets_without_vulnerabilities_are_skipped(tcs):
    unscanned = {'Name': 'd', 'Software': None}
    add_pages(
        'VirtualMachines',
        [asset('a'), asset('b', []), unscanned],
        [asset('c', [], ['1'])],
        [asset('e')],
    )
    assert names(tcs.vulns.virtualmachines()) == [('c', 'c-sw1', '1')]
    assert len(responses.calls) == 3


@responses.activate
@pytest.mark.parametrize('nodes', [[], [asset('a')]])
def test_no_vulnerabilities(tcs, nodes):
    add_pages('VirtualMachines', nodes)
    assert list(tcs.vulns.virtualmachines()) == []


@responses.activate
def test_finished_iterator_stays_finished(tcs):
    add_pages('VirtualMachines', [asset('a', ['1'])], [asset('b')])
    items = tcs.vulns.virtualmachines()
    assert names(items) == [('a', 'a-sw0', '1')]
    assert names(items) == []
