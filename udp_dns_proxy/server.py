import threading
import socket
from multiprocessing.pool import ThreadPool
from scapy.all import DNS, DNSQR, DNSRR

from .cache_handler import CacheHandler

class DnsProxyServer:

    REMOTE_SERVER_ADDR = ("9.9.9.9", 53)

    def __init__(self, bind_addr: tuple, remote_server_addr: tuple = REMOTE_SERVER_ADDR, n_threads = 8, printLogs = True):
    
        self.bind_addr = bind_addr
        self.remote_server_addr = remote_server_addr
        self.n_threads = n_threads
        self.cacheHandler = CacheHandler()
        self.log = self.log_func if printLogs else self.dummy_func


    def dummy_func(self, msg, lvl="INFO"):
        pass

    def log_func(self, msg, lvl="INFO"):
        print(f"[*] {lvl}:", msg)


    def serve(self):

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        server_socket.bind(self.bind_addr)
        
        self.log("[main-thread] Listening on ({}, {}) for incoming DNS requests ...".format(*self.bind_addr))
        self.log("[main-thread] Remote target server addr: ({}, {})".format(*self.remote_server_addr))

        try: 
        
            with ThreadPool(self.n_threads) as pool: # use a thread pool

                while True:
                    
                    # receive
                    dns_request, client_address = server_socket.recvfrom(1024)
                    self.log("[main-thread] Received {} bytes from ({}, {})".format(len(dns_request), *client_address))

                    # duplicate connection
                    client_conn = server_socket.dup()
                    
                    # apply task
                    pool.apply_async(self.handle_client, args=(client_conn, dns_request, client_address,))


        except KeyboardInterrupt as e:
            self.log("CTRL-C", lvl="INT")
        except Exception as e:
            self.log(e, lvl="ERROR")
        finally:
            pool.close()
            server_socket.close()
            self.log("Bye bye! :)")


    def handle_client(self, client_conn, dns_request, client_address):

        dns_tid, queries, _ = self.parse_dns(dns_request)
        
        self.log("[thread {}] handling client request from ({}, {}), DNS tid: {}, queries: {}".format(threading.current_thread().ident, *client_address, dns_tid, queries))

        # check match
        qname = queries[0]["qname"]
        qtype = queries[0]["qtype"]

        if qtype == 28: # ignore ipv6

            dns_response = self.create_dns_response(dns_tid, qname, qtype, "::")
        
        else:
            
            ip = self.cacheHandler.get(qname, qtype, self.log)

            if ip: 

                dns_response = self.create_dns_response(dns_tid, qname, qtype, ip)

            else:
                # ask remote server

                remote_conn = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                remote_conn.settimeout(2.0)
                
                # send
                self.log("[thread {}] sent query to ({}, {}), DNS tid: {}".format(threading.current_thread().ident, *self.remote_server_addr, dns_tid))
                remote_conn.sendto(dns_request, self.remote_server_addr)
                
                # receive
                dns_response, recvd_addr = None, (None, None)

                while recvd_addr != self.remote_server_addr:

                    try:
                        dns_response, recvd_addr = remote_conn.recvfrom(1024)

                        if recvd_addr == self.remote_server_addr:
                            dns_tid, queries, answers = self.parse_dns(dns_response)
                            self.log("[thread {}] received {} bytes from ({}, {}), DNS tid: {}, responses: {}".format(threading.current_thread().ident, len(dns_response), *recvd_addr, dns_tid, answers))
                            break

                    except socket.timeout:
                        self.log(f"[thread {threading.current_thread().ident}] Timeout waiting for response")
                        break
                    except Exception as e:
                        self.log(f"[thread {threading.current_thread().ident}] Error receiving data: {e}")
                        break
                    finally:
                        remote_conn.close()

        # send the response to the client  
        client_conn.sendto(dns_response, client_address)
        
        self.log("[thread {}] sent response to ({}, {}), DNS tid: {}".format(threading.current_thread().ident, *client_address, dns_tid))

        client_conn.close()
        return
    

    def parse_dns(self, dns_response: bytes):
        
        dns = DNS(dns_response)

        tid = dns.id

        queries = []
        for q in dns.qd:
            queries += [
                {
                    "qname": q.qname.decode("utf-8")[:-1:],
                    "qtype": q.qtype
                }
            ]

        answers = []
        for a in dns.an:
            answers += [
                {
                    "rrname": a.rrname.decode("utf-8")[:-1:],
                    "type": a.type,
                    "ttl": a.ttl,
                    "rdata": a.rdata.decode("utf-8")[:-1:] if isinstance(a.rdata, bytes) else a.rdata
                }
            ]
        

        return tid, queries, answers


    def create_dns_response(self, tid, qname, qtype, ip, response_ttl=60):

        # Create the DNS Question Section
        question = DNSQR(qname=qname, qtype=qtype, qclass=1)  # qclass=1 is 'IN'

        # Create the DNS Answer Section
        answer = DNSRR(
            rrname=qname,
            type=qtype,
            rclass=1,  # Class IN
            ttl=response_ttl,
            rdata=ip
        )


        dns = DNS(
            id=tid,             # Transaction ID must match the query's
            qr=1,               # 1 for Response
            opcode=0,           # Standard query
            aa=1,               # Authoritative Answer
            tc=0,               # Truncated (0 for complete response)
            rd=0,               # Recursion Desired
            ra=1,               # Recursion Available
            z=0,                # Reserved
            rcode=0,            # No error
            qdcount=1,          # 1 question
            ancount=1,          # 1 answer
            nscount=0,          # No authority records
            arcount=0,          # No additional records
            qd=question,        # Question section
            an=answer           # Answer section
        )

        return bytes(dns)
