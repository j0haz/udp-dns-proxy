import dns_proxy

if __name__ == "__main__":
    
    proxy = dns_proxy.DnsProxy( ("127.0.0.1", 1053) )

    proxy.cacheHandler.read_in_hosts("./hosts-files/test-hosts")
    
    proxy.serve()