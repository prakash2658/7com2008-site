#!/usr/bin/python
"""
7COM2008 Task 3 - 3 switches in a chain, H1 on s1 and H2 on s3, with
a NAT on s3 bridging to the public internet so H1 can reach the
render.com static site served from a public GitHub repository.

Note: on this mininet build, chaining .configDefault() onto addNAT()
returns None, which breaks the subsequent addLink.  The NAT is instead
attached via the 'connect' kwarg of addNAT, and configDefault() is
called separately on the returned NAT node.
"""
from mininet.net  import Mininet
from mininet.node import OVSSwitch, Controller
from mininet.cli  import CLI
from mininet.log  import setLogLevel, info
from mininet.link import TCLink

RENDER_URL = 'https://sevencom2008-site.onrender.com'


def topology():
    net = Mininet(controller=Controller, switch=OVSSwitch, link=TCLink)
    c0 = net.addController('c0')

    s1 = net.addSwitch('s1')
    s2 = net.addSwitch('s2')
    s3 = net.addSwitch('s3')

    h1 = net.addHost('h1', ip='10.0.0.1/24', defaultRoute='via 10.0.0.254')
    h2 = net.addHost('h2', ip='10.0.0.2/24', defaultRoute='via 10.0.0.254')

    # H1 on s1, H2 on s3, so H1's traffic crosses the full s1-s2-s3
    # chain before reaching the NAT and the public internet.
    net.addLink(h1, s1)
    net.addLink(s1, s2)
    net.addLink(s2, s3)
    net.addLink(h2, s3)

    # Attach NAT directly to s3 via the 'connect' kwarg, then run its
    # default config.  Do NOT chain .configDefault() on addNAT() -- some
    # mininet builds return None from configDefault, breaking addLink.
    nat = net.addNAT(ip='10.0.0.254', connect=s3)
    nat.configDefault()

    net.build()
    c0.start()
    for sw in (s1, s2, s3):
        sw.start([c0])

    info('*** At mininet>:\n')
    info('***   h1 ping -c 3 8.8.8.8\n')
    info('***   xterm h1\n')
    info('***   (inside xterm)  echo "nameserver 8.8.8.8" > /etc/resolv.conf\n')
    info('***   (inside xterm)  lynx %s\n' % RENDER_URL)

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
