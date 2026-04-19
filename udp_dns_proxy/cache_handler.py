import re
import threading
import configparser

class CacheHandler:

    def __init__(self):
        

        self.static_cache = {
            ("localhost", 1): "127.0.0.1",
            ("localhost", 28): "fe80::1",
        }


        self.regex_cache = {
            #("googlesyndication.com", 1): (re.compile(r".*\.googlesyndication\.com$"), "0.0.0.0"),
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

    
    def load_hosts_file(self, path) -> dict:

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
                ipv4 = self.is_ip_address(ip) == 1
                self.static_cache[ (host, 1 if ipv4 else 28) ] = ip 
                #print(f"Cached: {host} (type {1 if ipv4 else 28}) -> {ip}")  # Debug line
    

    def load_config(self, path):

        config = configparser.ConfigParser()
        config.read(path)

        for section in config:
            for regex in config[section]:
                ip = config[section][regex]
                try:
                    substr = self.extract_longest_non_special(regex)
                    typ = self.is_ip_address(ip)
                    if typ != -1:
                        self.regex_cache[(substr, typ)] = (re.compile(regex), ip)
                except Exception as e:
                    print(section, regex, ip, e)

    def is_ip_address(self, s):
        # IPv4 regex
        ipv4_pattern = r'^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'

        # IPv6 regex (simplified, covers most cases)
        ipv6_pattern = r'^([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}$'

        if re.match(ipv4_pattern, s):
            return 1 # IPv4
        elif re.match(ipv6_pattern, s):
            return 28 # IPv6
        else:
            return -1 # Not an IP address


    def extract_longest_non_special(self, s):
        # Regex metacharacters (excluding '.' since we handle \. separately)
        metachars = {'^', '$', '*', '+', '?', '{', '}', '[', ']', '|', '(', ')'}

        current = []
        longest = []
        i = 0
        n = len(s)

        while i < n:
            if s[i] == '\\' and i + 1 < n and s[i+1] == '.':
                # Treat \. as a literal dot
                current.append('.')
                i += 2
            elif s[i] not in metachars and s[i] != '\\':
                # Treat as non-special character
                current.append(s[i])
                i += 1
            else:
                # Metacharacter or unrecognized escape sequence
                if len(current) > len(longest):
                    longest = current.copy()
                current.clear()
                i += 1

        # Final check
        if len(current) > len(longest):
            longest = current

        return ''.join(longest)