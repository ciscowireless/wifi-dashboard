'''
This is a standalone testing script
'''
import time
import os
import re

from ncclient import manager, transport, operations
import xml.etree.ElementTree as ET

WLC_IP = "192.168.2.8"
OUTPUT_FILE = "netconf-xml.txt"

TEST_FILTER = '''
    <rrm-oper-data xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-wireless-rrm-oper">
        <ap-dot11-radar-data/>
    </rrm-oper-data>
'''

def netconf_rpc(filter, timeout = 60):

        try:
            netconf_output = ""
            start = time.time()
            with manager.connect(host=WLC_IP,
                                 port=830,
                                 username=os.environ["IOSXE_USER"],
                                 password=os.environ["IOSXE_PASS"],
                                 device_params={"name":"iosxe"},
                                 timeout=timeout,
                                 hostkey_verify=False) as ncc:
                netconf_output = ncc.get(filter=("subtree", filter)).data_xml
                netconf_output = re.sub('xmlns="[^"]+"', "", netconf_output)
            end = time.time()
            query_duration = round(end - start, 1)

        except transport.errors.AuthenticationError:
            print(f"NETCONF Authentication Error")       
        except operations.errors.TimeoutExpiredError:
            print(f"NETCONF Timeout ({timeout}sec)")
        except (transport.errors.SSHError, transport.errors.SessionError):
            print(f"NETCONF Error")
        else:
            print(f"Netconf query took {query_duration}s")

        return netconf_output


def parse(netconf_data):

    try:
        radar_data = ET.fromstring(netconf_data).findall(".//ap-dot11-radar-data")
                
    except ET.ParseError:
        print(f"XML parse error")

    else:
        dfs_events = []
        for ap in radar_data:
            mac = ap.findtext("wtp-mac")
            slot = ap.findtext("radio-slot-id")
            last_radar = ap.findtext("last-radar-on-radio")
            print(f"{mac} {slot} {last_radar}")

            for radar_info in ap.findall("radar-info"):
                for radar in radar_info.findall("radar-info"): #radar-info is double nested for some reason
                    channel = radar.findtext("channel-number")
                    timestamp = radar.findtext("radar-detected-timestamp")
                    print(f"{channel} {timestamp}")
            
                dfs_events.append({
                    "mac": mac,
                    "slot": slot,
                    "last_radar": last_radar,
                    "channel": channel,
                    "timestamp": timestamp
                })


def save(netconf_data):

    try:
        netconf_output = ET.fromstring(netconf_data)
        ET.indent(netconf_output, space="  ")
        pretty_xml = ET.tostring(netconf_output, encoding="unicode")
             
    except ET.ParseError:
        print(f"XML parse error")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(pretty_xml)
        print(f"Saved {OUTPUT_FILE}")


if __name__ == "__main__":

    data = netconf_rpc(TEST_FILTER)
    parse(data)
    save(data)
