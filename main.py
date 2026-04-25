from udp_dns_proxy.server import DnsProxyServer

if __name__ == "__main__":
    
    bind_addr = ("127.0.0.1", 1053)
    remote_server_addr = ("9.9.9.9", 53)

    proxy = DnsProxyServer( bind_addr, remote_server_addr = remote_server_addr, n_threads = 64, printLogs = True )

    proxy.cacheHandler.load_hosts_file("./config/test.hosts")
    proxy.cacheHandler.load_config("./config/test-regex.ini")
    
    proxy.serve()