import requests,urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class cacher:
    def __init__(self):
        self.table = {}
    def lookup(self, link):
        if link in self.table:
            return self.table[link]
        s=requests.get(link,verify=False)
        content = s.text
        self.table[link] = content
        return content