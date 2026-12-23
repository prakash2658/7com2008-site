#!/usr/bin/python
"""
7COM2008 Task 2 - 7-switch ring with remote ONOS controller.
ONOS must be running with openflow + fwd + hostprovider + lldpprovider
+ proxyarp activated before this script is launched, otherwise pingall
will stall on broadcast ARP in the ring.
"""
from mininet.net  import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.cli  import CLI
from mininet.log  import setLogLevel, info
from mininet.link import TCLink

TCP_SERVER = 'server1'
TCP_CLIENT = 'h3'
TCP_PORT   = 1160
ONOS_IP    = '127.0.0.1'
ONOS_PORT  = 6653


def topology():
    net = Mininet(controller=RemoteController, switch=OVSSwitch,
                  link=TCLink, autoSetMacs=False, waitConnected=True)
    c0 = net.addController('c0', controller=RemoteController,
                           ip=ONOS_IP, port=ONOS_PORT)

    # One OpenFlow 1.3 switch per lecture room + one in the server room.
    s = [net.addSwitch('s%d' % i, protocols='OpenFlow13') for i in range(1, 8)]

    # Hosts: Class B 172.16.1.x for lecture rooms, 172.16.2.x for servers.
    hosts = []
    for i in range(1, 7):
        hosts.append(net.addHost('h%d' % i, ip='172.16.1.%d/16' % i,
                                 mac='00:00:00:00:00:%02d' % i))
    server1 = net.addHost('server1', ip='172.16.2.1/16',
                          mac='00:00:00:00:01:01')
    server2 = net.addHost('server2', ip='172.16.2.2/16',
                          mac='00:00:00:00:01:02')

    # Attach each host to its room switch.
    for h, sw in zip(hosts, s[:6]):
        net.addLink(h, sw)
    net.addLink(server1, s[6])
    net.addLink(server2, s[6])

    # Close the ring between switches.
    for i in range(6):
        net.addLink(s[i], s[i+1])
    net.addLink(s[6], s[0])    # close ring

    net.build()
    c0.start()
    for sw in s:
        sw.start([c0])

    info('*** Wait 15-20s for LLDP, then at mininet>:\n')
    info('***   pingall\n')
    info('***   %s iperf -s -p %d -i 1 &\n' % (TCP_SERVER, TCP_PORT))
    info('***   %s iperf -c %s -t 120 -p %d -i 1\n' %
         (TCP_CLIENT, TCP_SERVER, TCP_PORT))

    CLI(net)
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    topology()
