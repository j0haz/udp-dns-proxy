from udp_dns_proxy.server import DnsProxyServer
import unittest
import re

class TestStringMethods(unittest.TestCase):


    def test_regex_cache(self):
        
        proxy = DnsProxyServer(('127.0.0.1', 5353))
        proxy.cacheHandler.static_cache = {}
        proxy.cacheHandler.regex_cache = {}

        proxy.cacheHandler.regex_cache = {("googlesyndication.com", 1): (re.compile(r".*\.googlesyndication\.com$"), "0.0.0.0")}
        ip = proxy.cacheHandler.get("rq3rf932f3f.googlesyndication.com", 1, proxy.dummy_func)
        self.assertEqual(ip, '0.0.0.0')
        ip = proxy.cacheHandler.get("rq3rf932f3f.googlesyndication.com.api", 1, proxy.dummy_func)
        self.assertEqual(ip, None)

    def test_parse_dns(self):
        
        proxy = DnsProxyServer(('127.0.0.1', 5353))
        proxy.cacheHandler.static_cache = {}
        proxy.cacheHandler.regex_cache = {}

        dns_response = b"\xd5\x79\x81\x80\x00\x01\x00\x03\x00\x00\x00\x01\x06\x6d\x6f\x62" \
            b"\x69\x6c\x65\x06\x65\x76\x65\x6e\x74\x73\x04\x64\x61\x74\x61\x09" \
            b"\x6d\x69\x63\x72\x6f\x73\x6f\x66\x74\x03\x63\x6f\x6d\x00\x00\x01" \
            b"\x00\x01\xc0\x0c\x00\x05\x00\x01\x00\x00\x00\x68\x00\x27\x06\x6d" \
            b"\x6f\x62\x69\x6c\x65\x06\x65\x76\x65\x6e\x74\x73\x04\x64\x61\x74" \
            b"\x61\x0e\x74\x72\x61\x66\x66\x69\x63\x6d\x61\x6e\x61\x67\x65\x72" \
            b"\x03\x6e\x65\x74\x00\xc0\x3e\x00\x05\x00\x01\x00\x00\x00\x2c\x00" \
            b"\x29\x10\x6f\x6e\x65\x64\x73\x63\x6f\x6c\x70\x72\x64\x77\x75\x73" \
            b"\x30\x31\x06\x77\x65\x73\x74\x75\x73\x08\x63\x6c\x6f\x75\x64\x61" \
            b"\x70\x70\x05\x61\x7a\x75\x72\x65\xc0\x29\xc0\x71\x00\x01\x00\x01" \
            b"\x00\x00\x00\x04\x00\x04\x14\xbd\xad\x02\x00\x00\x29\x02\x00\x00" \
            b"\x00\x00\x00\x00\x00"
        tid, queries, answers = proxy.parse_dns(dns_response)
        self.assertEqual(tid, 54649)
        self.assertEqual(queries, [{'qname': 'mobile.events.data.microsoft.com', 'qtype': 1}])
        self.assertEqual(answers, [{'rrname': 'mobile.events.data.microsoft.com', 'type': 5, 'ttl': 104, 'rdata': 'mobile.events.data.trafficmanager.net'}, {'rrname': 'mobile.events.data.trafficmanager.net', 'type': 5, 'ttl': 44, 'rdata': 'onedscolprdwus01.westus.cloudapp.azure.com'}, {'rrname': 'onedscolprdwus01.westus.cloudapp.azure.com', 'type': 1, 'ttl': 4, 'rdata': '20.189.173.2'}])


    def test_read_in_hosts(self):
        
        proxy = DnsProxyServer(('127.0.0.1', 5353))
        proxy.cacheHandler.static_cache = {}
        proxy.cacheHandler.regex_cache = {}
        
        hosts_file = "../hosts-files/test-hosts-file"
        hosts = proxy.cacheHandler.load_hosts_file( hosts_file )
        ip = proxy.cacheHandler.get("test.com", 1, proxy.dummy_func)
        self.assertEqual(ip, '127.0.0.1')
        ip = proxy.cacheHandler.get("test.de", 1, proxy.dummy_func)
        self.assertEqual(ip, '127.0.0.1')
        ip = proxy.cacheHandler.get("niemand.de", 1, proxy.dummy_func)
        self.assertEqual(ip, None)

if __name__ == '__main__':
    unittest.main()