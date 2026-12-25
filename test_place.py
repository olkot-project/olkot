import json
import unittest

from execution_feedback import ReadFailure, run_read
from test_failover import route


class PlaceBackup(unittest.TestCase):
    def test_bind_city_and_state_before_accepting_an_internal_point(self):
        from us_places import place_url
        url=place_url("Portland","Oregon")
        self.assertNotEqual(url,place_url("Portland","Maine"))
        for name in ["City'","A & B","North 1","", "Main Street, Anytown"]:
            self.assertIsNone(place_url(name,"Oregon"))
        alt=dict(route("readm3"),tool="read_url",arguments={"url":url},dependency="independent")
        plan=dict(route("endtext"),action="extract_page",fallback=alt,checks=["us_location"],
                  location=dict(city="Portland",state="Oregon"))
        attrs=dict(STATE="41",BASENAME="Portland",INTPTLAT="+45.5369506",INTPTLON="-122.6499710")
        def check(rows,source=url,metadata=None,**kwargs):
            def invoke(entry):
                if entry["id"]=="endtext":
                    raise ReadFailure("source_unavailable")
                doc=json.dumps(dict(features=[dict(attributes=row) for row in rows],**kwargs))
                raw=f"# query\n\nSource: {source} (text, {len(doc):,} characters)\n\n{doc}"
                info=dict(url=url,finalUrl=url,truncated=False,kind="text",mime="application/json",
                          chars=len(doc),bytes=len(doc.encode()),text=doc)
                info.update(metadata or {})
                return dict(content=[dict(type="text",text=raw)],structuredContent=info)
            return run_read(plan,invoke,approve=lambda *a:True,validate=lambda *a:True)
        self.assertEqual(check([attrs])[0],"readm3")
        for override in (dict(truncated=True),dict(text="{}"),dict(finalUrl=url+"extra"),dict(chars=0)):
            with self.assertRaises(ReadFailure):
                check([attrs],metadata=override)
        for rows in [[],[attrs,attrs],[dict(attrs,STATE="23")],[dict(attrs,BASENAME="Other")],
                     [dict(attrs,INTPTLAT="NaN")],[dict(attrs,INTPTLON="-183")]]:
            with self.assertRaises(ReadFailure):
                check(rows)
        with self.assertRaises(ReadFailure):
            check([attrs],source=url+"extra")
        with self.assertRaises(ReadFailure):
            check([attrs],exceededTransferLimit=True)
