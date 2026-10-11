import unittest
from experiments.ordinary_discovery.startup_causal_ledger import extract
RAW=b""" read packet: $T11thread:a;thread-pcs:100;#00
 send packet: $Z0,200,4#00
 read packet: $OK#00
 send packet: $c#00
 read packet: $T05thread:a;thread-pcs:200;#00
 send packet: $z0,200,4#00
 read packet: $OK#00
 send packet: $vCont;s:a#00
 read packet: $T05thread:a;thread-pcs:204;#00
 send packet: $Z0,200,4#00
 read packet: $OK#00
 send packet: $c#00
 read packet: $T11thread:a;thread-pcs:300;#00
 send packet: $Z0,400,4#00
 read packet: $OK#00
"""
class LedgerTests(unittest.TestCase):
 def test_episodes_and_interval_are_distinct(self):
  m=extract(RAW,10)
  self.assertEqual([(r['installation_line'],r['removal_line']) for r in m['site_episodes']],[(2,6),(10,None)])
  self.assertEqual([r['request_line'] for r in m['execution_requests']],[4,8,12])
  self.assertEqual(m['still_installed_at_READY'],['0x200'])
  self.assertEqual(m['site_episodes'][0]['hits'][0]['line'],5)
  self.assertEqual(m['execution_requests'][0]['responsible_API_call_or_plan'],'UNKNOWN_NO_CAUSAL_ID')
 def test_history_echo_does_not_create_request(self):
  m=extract(b'history[0] send packet: $Z0,123,4#00\n'+RAW,10)
  self.assertEqual(len(m['site_episodes']),2)
 def test_duplicate_active_site_refuses(self):
  with self.assertRaises(ValueError):extract(RAW.replace(b' send packet: $c#00',b' send packet: $Z0,200,4#00\n read packet: $OK#00',1),10)
 def test_batch_requires_decoder(self):
  with self.assertRaises(ValueError):extract(b' send packet: $jMultiBreakpoint:x#00\n'+RAW,10)
 def test_wrong_thread_and_missing_boundary_refuse(self):
  for raw,thread in [(RAW,11),(RAW.replace(b'T11thread:a',b'T05thread:a',1),10)]:
   with self.assertRaises(ValueError):extract(raw,thread)
 def test_unpaired_response_does_not_install(self):
  m=extract(RAW.replace(b' read packet: $OK#00',b' read packet: $E02#00',1),10)
  self.assertEqual(m['site_episodes'][0]['response']['status'],'UNPAIRED_UNKNOWN')
