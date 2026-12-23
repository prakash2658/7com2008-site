#!/usr/bin/python
"""
7COM2008 Wireless Mobile and Cloud Networking - Task 1
Two DI524 APs on separate SSIDs (ssid-ap1 / ssid-ap2), WPA2, failMode
standalone. STA1 moves from (50,30) to (90,30) over t=10..20 s.
Handover is defused with a no-op patch: mn-wifi 2.7's do_handover has
a thread race in wpa_cli roam that would otherwise disassociate STA1
mid-mobility. STA1 therefore stays associated with AP1 throughout;
traffic to UDP (associated with AP2) crosses the AP1-AP2 cable.
AP ranges are set to 80 m so that AP1's signal still reaches STA1 at
(90, 30) after mobility, keeping the link up end-to-end.
"""

# NO-OP mn-wifi's do_handover: never disconnect or re-associate during
# mobility. Required because mn-wifi 2.7 has a thread race in wpa_cli
# roam that otherwise leaves sta1 unassociated.
import mn_wifi.mobility as _mob
if hasattr(_mob, 'mobility') and hasattr(_mob.mobility, 'do_handover'):
    _mob.mobility.do_handover = lambda *a, **k: None

from mininet.log               import setLogLevel, info
from mn_wifi.cli               import CLI
from mn_wifi.net               import Mininet_wifi
from mn_wifi.link              import wmediumd
from mn_wifi.wmediumdConnector import interference

STUDENT_ID = '25103990'
UDP_PORT   = 5616

def topology():
    net = Mininet_wifi(link=wmediumd, wmediumd_mode=interference)

    ap1 = net.addAccessPoint('ap1', ssid='ssid-ap1', mode='g', channel='1',
        passwd=STUDENT_ID, encrypt='wpa2',
        failMode='standalone', position='30,50,0', range=80)
    ap2 = net.addAccessPoint('ap2', ssid='ssid-ap2', mode='g', channel='6',
        passwd=STUDENT_ID, encrypt='wpa2',
        failMode='standalone', position='120,50,0', range=80)

    sta1 = net.addStation('sta1', ip='192.168.1.10/24',
        position='50,30,0', passwd=STUDENT_ID, encrypt='wpa2')
    udp  = net.addStation('udp',  ip='192.168.1.20/24',
        position='120,30,0', passwd=STUDENT_ID, encrypt='wpa2')

    net.setPropagationModel(model='logDistance', exp=3)
    net.configureWifiNodes()
    net.addLink(ap1, ap2)
    net.plotGraph(max_x=200, max_y=200)

    net.build()
    ap1.start([])
    ap2.start([])

    # Mobility declared AFTER build() + AP start to avoid the
    # 'concurrent poll() invocation' race in mn-wifi 2.7.
    net.startMobility(time=0, mob_rep=1, reverse=False)
    net.mobility(sta1, 'start', time=10, position='50,30,0')
    net.mobility(sta1, 'stop',  time=20, position='90,30,0')
    net.stopMobility(time=25)

    info('*** After mobility at mininet-wifi> prompt:\n')
    info('***   sta1 iw dev sta1-wlan0 link\n')
    info('***   sta1 iw dev sta1-wlan0 scan | egrep "SSID|signal"\n')
    info('***   sta1 ping -c 4 udp\n')
    info('***   udp  iperf -s -u -p %d -i 1 &\n' % UDP_PORT)
    info('***   sta1 iperf -c 192.168.1.20 -u -b 10M -t 120 -p %d\n' % UDP_PORT)

    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    topology()
