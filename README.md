
### 📜 Disclaimer
I know that python is not the optimal language when it comes to mission critical tasks like name resolution over network. For productive use non-interpreted languages shall be preferred.
Anyway that did not hinder me to test the performance of an multithreaded UDP-server for name resolution using Python 3.13.5, especially in combination with regular expression rules for domain name matching.\
Additionally, this repository could have an educational impact on some people and be useful for certain research projects. First tests showed decent web page loading times that were sufficient enough for daily browsing (even if the ISP-connection was horrible again while i tested and wrote this 🥲)

### ⏳ More info coming soon ... 
still under development
#### planning to do:
- [ ] include DNS-response caching 
- [x] make configuration easier using .ini or .yml files -> I decided to use the in-built configparser to read in .ini-files instead of relying on 3rd party library for .yaml
- [ ] support more variation of dns-requests (qtype)
- [ ] performance tests
    - [ ] web page loading times for different configurations
    - [ ] comparison with other dns servers like dnsmasq
- ...
