from udp_dns_proxy.server import DnsProxyServer

if __name__ == "__main__":
    
    bind_addr = ("127.0.0.1", 1053)
    remote_server_addr = ("9.9.9.9", 53)

    proxy = DnsProxyServer( ("127.0.0.1", 1053), remote_server_addr=remote_server_addr, n_threads=64, printLogs=True )

    proxy.cacheHandler.read_in_hosts("./hosts-files/test-hosts-file")
    
    proxy.serve()