"""Isolated smoke/regression tests. No production DB, datasets, or live Ollama needed."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

# Child process is used so imports cannot touch the existing project's database.
if __name__ == '__main__' and '--fixture' not in sys.argv:
    with tempfile.TemporaryDirectory(prefix='ted_backend_test_') as folder:
        root=Path(folder); backend=root/'backend'; backend.mkdir()
        for file in Path(__file__).resolve().parent.glob('*.py'):
            shutil.copy2(file,backend/file.name)
        subprocess.run([sys.executable,str(backend/Path(__file__).name),'--fixture'],check=True,cwd=backend)
    raise SystemExit(0)

if '--fixture' in sys.argv:
    sys.argv.remove('--fixture')
    import types
    import pandas as pd
    from unittest.mock import patch
    from fastapi.testclient import TestClient
    rows=[
        dict(title='Machine learning in healthcare',speaker_name='Example A',about_talk='Machine learning classification and healthcare data',about_speaker='Researcher',tags='machine learning,healthcare',categories='AI & Machine Learning',Link='https://www.ted.com/talks/example_a',views=100,similarity_score=.8),
        dict(title='Python programming basics',speaker_name='Example B',about_talk='Python programming functions and data structures',about_speaker='Teacher',tags='python,programming',categories='Technology & Innovation',Link='https://www.ted.com/talks/example_b',views=90,similarity_score=.7),
        dict(title='The ocean',speaker_name='Example C',about_talk='Ocean wildlife',about_speaker='Biologist',tags='ocean',categories='Environment & Climate',Link='https://www.ted.com/talks/example_c',views=80,similarity_score=.3)]
    frame=pd.DataFrame(rows)
    frame.to_csv(Path(__file__).resolve().parent.parent/'ted_talks_categorized.csv',index=False)
    stub=types.ModuleType('recommender')
    stub.search_talks=lambda query,n=5,mode='hybrid': frame.head(n).copy()
    sys.modules['recommender']=stub
    os.environ['TED_REQUIRE_AUTH']='0'
    import main
    import conversational_ai as chat
    from evaluate_recommender import metrics

    class BackendTests(unittest.TestCase):
        @classmethod
        def setUpClass(cls):
            cls.client=TestClient(main.app)
            cls.client.__enter__()
            for uid in ('fixture_a','fixture_b'):
                response=cls.client.post('/agent/register',json={'user_id':uid,'learning_goal':'machine learning','preferred_topics':['AI'],'skill_level':'Beginner','daily_learning_minutes':30})
                assert response.status_code==200,response.text

        @classmethod
        def tearDownClass(cls): cls.client.__exit__(None,None,None)

        def test_search_and_category(self):
            self.assertEqual(self.client.get('/search',params={'query':'AI'}).json()['total_recommendations'],3)
            self.assertEqual(self.client.get('/category/AI%20%26%20Machine%20Learning').json()['total_talks'],1)
            self.assertEqual(self.client.get('/talks/popular').json()['talks'][0]['title'],rows[0]['title'])

        def test_dashboard(self):
            result=self.client.get('/agent/dashboard/fixture_a')
            self.assertEqual(result.status_code,200,result.text)
            self.assertEqual(result.json()['recommendations']['status'],'success')
            self.assertTrue(result.json()['learning_path']['learning_path'])

        def test_interactions(self):
            body={'user_id':'fixture_a','talk_title':rows[0]['title'],'speaker_name':rows[0]['speaker_name'],'interaction_type':'liked'}
            for _ in range(2): self.assertEqual(self.client.post('/agent/interactions',json=body).status_code,200)
            history=self.client.get('/agent/interactions/fixture_a').json()['interactions']
            self.assertEqual(sum(r['interaction_type']=='liked' for r in history),1)
            self.assertEqual(self.client.post('/agent/interactions/remove',json=body).json()['removed'],1)
            self.assertEqual(self.client.get('/agent/interactions/fixture_a').json()['interactions'],[])

        def test_plan_progress_persistence(self):
            url='/agent/daily-plan/fixture_a'; params={'plan_date':'2026-01-01'}
            response=self.client.get(url,params=params); self.assertEqual(response.status_code,200,response.text)
            plan=response.json(); self.assertGreater(len(plan['tasks']),1)
            self.assertEqual(plan['total_planned_minutes'],30)
            task=plan['tasks'][0]['title']
            result=self.client.post('/agent/progress/update',json={'user_id':'fixture_a','task_title':task,'plan_date':'2026-01-01','completed':True})
            self.assertEqual(result.status_code,200,result.text)
            again=self.client.get(url,params=params).json()
            self.assertTrue(again['tasks'][0]['completed'])
            progress=self.client.get('/agent/progress/fixture_a').json()['overall_progress']
            self.assertEqual(progress['total_tasks'],len(plan['tasks'])); self.assertEqual(progress['completed_tasks'],1)
            self.assertLess(progress['completion_percentage'],100)
            self.assertEqual(self.client.get(url,params={'plan_date':'2026-01-02'}).json()['learning_day'],2)

        def test_topic_and_memory(self):
            self.assertEqual(chat.detect_intent('Teach me Python functions'),'general')
            self.assertEqual(chat._topic('Create a machine learning roadmap for me','learning_path'),'machine learning')
            self.assertEqual(chat._topic('Create a Python learning roadmap','learning_path'),'Python')
            response=self.client.post('/agent/chat',json={'user_id':'fixture_a','message':'Recommend TED Talks about machine learning'})
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()['data']['recommendations'][0]['title'],rows[0]['title'])
            self.assertEqual(len(response.json()['data']['recommendations']),1)
            response=self.client.post('/agent/chat',json={'user_id':'fixture_a','message':'Create a Python learning roadmap'})
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()['data']['learning_goal'],'Python')
            self.assertEqual(self.client.get('/agent/profile/fixture_a').json()['profile']['learning_goal'],'machine learning')
            def mock_chunks(msg,ctx,history):
                self.assertTrue(any('machine learning' in turn['question'] for turn in history)); yield 'Example ';yield 'answer'
            with patch.object(chat,'_qwen_chunks',mock_chunks):
                result=self.client.post('/agent/chat/stream',json={'user_id':'fixture_a','message':'Explain more'})
            events=[json.loads(line) for line in result.text.splitlines()]
            self.assertEqual([e['type'] for e in events],['meta','delta','delta','done'])
            self.assertEqual(events[-1]['response'],'Example answer')
            self.assertEqual(len(self.client.get('/agent/chat/history/fixture_a').json()['history']),3)
            self.assertEqual(self.client.get('/agent/chat/history/fixture_b').json()['history'],[])
            self.assertEqual(self.client.delete('/agent/chat/history/fixture_a').status_code,200)
            self.assertEqual(self.client.get('/agent/chat/history/fixture_a').json()['history'],[])

        def test_auth_opt_in(self):
            with patch.dict(os.environ,{'TED_REQUIRE_AUTH':'1'}),patch('auth_guard._verify',return_value={'uid':'fixture_a'}):
                self.assertEqual(self.client.get('/agent/profile/fixture_a').status_code,401)
                headers={'Authorization':'Bearer fixture-token'}
                self.assertEqual(self.client.get('/agent/profile/fixture_b',headers=headers).status_code,403)
                self.assertEqual(self.client.get('/agent/profile/fixture_a',headers=headers).status_code,200)
                response=self.client.post('/agent/chat',headers=headers,json={'user_id':'fixture_b','message':'Hello'})
                self.assertEqual(response.status_code,403)

        def test_metrics(self):
            a=('a','x');b=('b','y');c=('c','z')
            result=metrics([a,b],{a:2,b:0,c:1},2)
            self.assertEqual(result['precision_at_k'],.5)
            self.assertEqual(result['pool_recall_at_k'],.5)
            self.assertEqual(result['mrr_at_k'],1)

    unittest.main(verbosity=2)
