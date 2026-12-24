import unittest
from execution_feedback import run_read
from test_failover import route
from response_check import response_failure

class CompleteDocument(unittest.TestCase):
    def test_partial_envelope(self):
        for action,text in [('extract_pdf_text','{"text":"first page","nextStart":500}'),
                            ('list_repository_files','{"truncated":true,"files_shown":10}'),
                            ('list_repository_files','names (列表不完整)')]:
            p=dict(route('first'),action=action,fallback=route('second'))
            def invoke(r):
                return {'content':[{'type':'text','text':text if r['id']=='first' else 'complete'}]}
            result=run_read(p,invoke,approve=lambda *a:True,validate=lambda *a:True)
            self.assertEqual(result[0],'second')
    def test_pagination_context(self):
        self.assertIsNone(response_failure({'nextStart':50}))
        self.assertIsNone(response_failure({'nextStart':None},require_complete=True))
