import json
import unittest
from response_check import meets_requirements


class SourceShapes(unittest.TestCase):
    def test_group_header_and_rows(self):
        entry={"id":"gitpicker","arguments":{"owner":"org","repo":"cli","kind":"pr"}}
        def valid(text):
            return meets_requirements({"action":"list_open_pull_requests"},entry,{"content":[{"text":text}]})
        body="org/cli 打开的 PR 列表，第 1 页：\n- #12 **Update docs**"
        self.assertTrue(valid(body))
        for wrong in (body.replace("org/","other/"),body.replace("PR","Issue"),body.replace("打开","关闭"),body.split("\n")[0]):
            self.assertFalse(valid(wrong))
        entry["id"]="unrelated"
        self.assertFalse(valid(body))

    def test_endpoint_matches_records(self):
        url="https://api.github.com/repos/org/cli/pulls?state=open&per_page=5"
        def valid(**updates):
            row={"state":"open","number":7,"html_url":"https://github.com/org/cli/pull/7","title":"ci"}
            row.update(updates)
            txt="# Summary\n\nSource: "+url+" (text)\n\n"+json.dumps([row])
            return meets_requirements({"action":"list_open_pull_requests"},{"arguments":{"url":url}},{"content":[{"text":txt}]})
        self.assertTrue(valid())
        self.assertFalse(valid(state="closed"))
        self.assertFalse(valid(number=9))
        self.assertFalse(valid(html_url="https://github.com/org/alt/pull/7"))

    def test_empty_holidays(self):
        self.assertFalse(meets_requirements({"action":"list_holidays"},{},{"content":[{"text":"(empty response)"}]}))
