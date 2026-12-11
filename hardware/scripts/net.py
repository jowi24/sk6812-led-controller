import re
def parse(path):
    s=open(path).read()
    comps={}
    for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "([^"]+)"\)',s):
        comps[m.group(1)]=(m.group(2),m.group(3))
    nets={}
    i=s.find('(nets')
    for blk in re.split(r'\(net\s',s[i:])[1:]:
        n=re.search(r'\(name\s+"([^"]*)"',blk).group(1)
        nets[n]=re.findall(r'\(ref\s+"([^"]+)"\)\s*\(pin\s+"([^"]+)"',blk)
    return comps,nets
