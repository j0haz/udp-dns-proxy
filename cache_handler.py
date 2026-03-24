import re
import threading

class CacheHandler:

    def __init__(self):
        

        self.static_cache = {
            ("localhost", 1): "127.0.0.1",
            ("localhost", 28): "fe80::1",
        }


        self.regex_cache = {
            ("googlesyndication.com", 1): (re.compile(r".*\.googlesyndication\.com$"), "0.0.0.0"),
        }



    def get(self, qname, qtype, log_func):
        
        key = (qname, qtype)

        if key in self.static_cache:
            ip = self.static_cache[key]
            log_func("[thread {}] static match found: ({}, {}) -> {}".format(threading.current_thread().ident, qname, qtype, ip))
            return ip

        ip = self.check_regex_cache(qname, qtype)
        if ip: 
            log_func("[thread {}] regex match found: ({}, {}) -> {}".format(threading.current_thread().ident, qname, qtype, ip))
        
        return ip

    def check_regex_cache(self, qname, qtype):

        for qn, qt in list(self.regex_cache.keys()):
            if qn in qname and qt == qtype:
                regex, ip = self.regex_cache[(qn, qt)]
                if regex.match(qname):
                    return ip
        
        return None

    
    def read_in_hosts(self, path) -> dict:

        hosts = []

        with open(path, "r") as f:
            for line in f.readlines():

                if len(line.replace(" ", "")) != 0 and \
                    not line.replace(" ", "").startswith("#"):
                
                    line = line.strip() 

                    # t = list(set(line.split()) - set("")) # INDETERMINISTIC: set() does not preserve order
                    t = [token for token in line.split() if token]
                    #print(f"Parsed line: '{line}' -> tokens: {t}")  # Debug line

                    if len(t) == 2:
                        hosts += [ t ]

            for ip, host in hosts:
                ipv4 = "." in ip
                self.static_cache[ (host, 1 if ipv4 else 28) ] = ip 
                #print(f"Cached: {host} (type {1 if ipv4 else 28}) -> {ip}")  # Debug line