from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Notice, TaskCompletion, TimetableTask


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class AuthenticationTests(TestCase):
    password = 'Orbit!Maple9274'

    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(
            username='student', password=cls.password,
        )

    def signup_data(self, **changes):
        data = {
            'username': 'newstudent',
            'password1': self.password,
            'password2': self.password,
        }
        data.update(changes)
        return data

    def test_anonymous_home_has_account_links(self):
        response = self.client.get(reverse('learning:home'))
        self.assertContains(response, reverse('learning:signup'))
        self.assertContains(response, reverse('learning:login'))
        self.assertNotContains(response, 'Welcome,')

    def test_account_forms_render_with_csrf_and_password_fields(self):
        for name, template in [('signup', 'signup.html'), ('login', 'login.html')]:
            with self.subTest(name=name):
                response = self.client.get(reverse(f'learning:{name}'))
                self.assertTemplateUsed(response, f'registration/{template}')
                self.assertContains(response, 'csrfmiddlewaretoken')
                self.assertContains(response, 'type="password"')

    def test_signup_hashes_password_and_redirects_to_login(self):
        response = self.client.post(reverse('learning:signup'), self.signup_data())
        self.assertRedirects(response, reverse('learning:login'))
        student = get_user_model().objects.get(username='newstudent')
        self.assertNotEqual(student.password, self.password)
        self.assertTrue(student.check_password(self.password))
        self.assertFalse(student.is_staff)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_invalid_signup_does_not_create_user(self):
        cases = [
            ({'username': 'student'}, 'username'),
            ({'password2': 'Different!9274'}, 'password2'),
            ({'password1': '123', 'password2': '123'}, 'password2'),
            ({'username': ''}, 'username'),
        ]
        for changes, field in cases:
            with self.subTest(changes=changes):
                response = self.client.post(reverse('learning:signup'), self.signup_data(**changes))
                self.assertEqual(response.status_code, 200)
                self.assertIn(field, response.context['form'].errors)
                self.assertEqual(get_user_model().objects.count(), 1)
                self.assertNotIn(SESSION_KEY, self.client.session)

    def test_login_shows_username_and_logout_clears_session(self):
        response = self.client.post(reverse('learning:login'), {
            'username': 'student', 'password': self.password,
        }, follow=True)
        self.assertRedirects(response, reverse('learning:home'))
        self.assertContains(response, 'Welcome, student!')
        self.assertContains(response, reverse('learning:logout'))
        self.assertEqual(self.client.session[SESSION_KEY], str(self.student.pk))
        response = self.client.post(reverse('learning:logout'), follow=True)
        self.assertRedirects(response, reverse('learning:home'))
        self.assertNotIn(SESSION_KEY, self.client.session)
        self.assertNotContains(response, 'Welcome, student!')

    def test_wrong_password_and_inactive_account_cannot_login(self):
        for inactive in [False, True]:
            with self.subTest(inactive=inactive):
                self.student.is_active = not inactive
                self.student.save()
                response = self.client.post(reverse('learning:login'), {
                    'username': 'student',
                    'password': self.password if inactive else 'incorrect',
                })
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['form'].non_field_errors())
                self.assertNotIn(SESSION_KEY, self.client.session)

    def test_login_next_accepts_local_path_and_rejects_external_url(self):
        for destination, expected in [
            (reverse('learning:science'), reverse('learning:science')),
            ('https://example.com/', reverse('learning:home')),
        ]:
            with self.subTest(destination=destination):
                self.client.logout()
                response = self.client.post(reverse('learning:login'), {
                    'username': 'student', 'password': self.password, 'next': destination,
                })
                self.assertRedirects(response, expected)

    def test_signed_in_signup_redirects_home(self):
        self.client.force_login(self.student)
        self.assertRedirects(self.client.get(reverse('learning:signup')), reverse('learning:home'))

    def test_logout_requires_post(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('learning:logout')).status_code, 405)
        self.assertIn(SESSION_KEY, self.client.session)

    def test_account_posts_require_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        for name in ['signup', 'login', 'logout']:
            with self.subTest(name=name):
                self.assertEqual(client.post(reverse(f'learning:{name}'), {}).status_code, 403)

    def test_full_flow_with_csrf_enforced(self):
        client = Client(enforce_csrf_checks=True)
        signup_url = reverse('learning:signup')
        client.get(signup_url)
        response = client.post(signup_url, {
            **self.signup_data(), 'csrfmiddlewaretoken': client.cookies['csrftoken'].value,
        })
        self.assertRedirects(response, reverse('learning:login'))
        response = client.post(reverse('learning:login'), {
            'username': 'newstudent', 'password': self.password,
            'csrfmiddlewaretoken': client.cookies['csrftoken'].value,
        }, follow=True)
        self.assertContains(response, 'Welcome, newstudent!')
        response = client.post(reverse('learning:logout'), {
            'csrfmiddlewaretoken': client.cookies['csrftoken'].value,
        }, follow=True)
        self.assertNotContains(response, 'Welcome, newstudent!')
        self.assertNotIn(SESSION_KEY, client.session)


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class TimetableTests(TestCase):
    def test_task_workflow_and_account_isolation(self):
        timetable = reverse('learning:timetable')
        self.assertRedirects(self.client.get(timetable), f"{reverse('learning:login')}?next={timetable}")
        owner = get_user_model().objects.create_user(username='owner')
        other = get_user_model().objects.create_user(username='other')
        self.client.force_login(owner)
        response = self.client.post(timetable, {
            'title': 'Read Macbeth', 'day': '2026-12-03', 'start_time': '09:30', 'notes': 'Act one',
        }, follow=True)
        self.assertContains(response, 'Read Macbeth')
        task = TimetableTask.objects.get(owner=owner)
        edit = reverse('learning:edit_task', args=[task.pk])
        change = reverse('learning:change_task', args=[task.pk])
        self.assertEqual(self.client.get(change).status_code, 405)
        self.client.post(change, {'action': 'toggle'})
        response = self.client.post(edit, {'title': 'Read poetry', 'day': '2026-12-04'}, follow=True)
        self.assertContains(response, 'Read poetry')
        self.assertContains(response, '1 of 1 complete')
        self.assertNotContains(self.client.get(f'{timetable}?day=2026-12-03'), 'Read poetry')
        self.client.force_login(other)
        self.assertNotContains(self.client.get(f'{timetable}?day=2026-12-04'), 'Read poetry')
        self.assertEqual(self.client.get(edit).status_code, 404)
        self.assertEqual(self.client.post(change, {'action': 'delete'}).status_code, 404)
        self.client.force_login(owner)
        self.client.post(change, {'action': 'delete'})
        self.assertFalse(TimetableTask.objects.exists())

@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class MissionTests(TestCase):
    def test_dashboard_links_every_mission_and_unknown_mission_returns_404(self):
        from .mission_data import MISSIONS

        home = self.client.get(reverse('learning:home'))
        for slug, mission in MISSIONS.items():
            with self.subTest(slug=slug):
                path = reverse('learning:mission', args=[slug])
                self.assertContains(home, path)
                page = self.client.get(path)
                self.assertContains(page, mission['title'])
                self.assertContains(page, 'Final Mission Challenge')
        self.assertEqual(self.client.get(reverse('learning:mission', args=['unknown'])).status_code, 404)

    def test_tutor_context_csrf_and_practice_reply(self):
        import json
        from unittest.mock import patch

        client = Client(enforce_csrf_checks=True)
        path = reverse('learning:chat')
        context = client.get(path, {'context': 'planet:mars'}).json()
        self.assertEqual(context['persona'], 'Mars Rover')
        self.assertEqual(len(context['prompts']), 3)
        lesson = client.get(path, {'context': 'english:advanced-1'}).json()
        self.assertEqual(lesson['label'], 'Shakespearean language and word order')
        solar = client.get(path, {'context': 'planet:sun'}).json()
        self.assertEqual(solar['persona'], 'Solar Physicist')

        data = json.dumps({'context': 'mission:rover:4', 'message': 'Give me the answer'})
        self.assertEqual(client.post(path, data, content_type='application/json').status_code, 403)
        with patch('learning.chat.model_settings', return_value=None):
            response = client.post(path, data, content_type='application/json',
                                   headers={'X-CSRFToken': context['csrfToken']})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['mode'], 'practice')
        self.assertIn('Which clue', response.json()['reply'])

    def test_live_tutor_receives_context_and_uses_fallback_on_provider_failure(self):
        import json
        from urllib.error import URLError
        from unittest.mock import patch

        path = reverse('learning:chat')
        self.client.force_login(get_user_model().objects.create_user(username='cadet'))
        data = json.dumps({'context': 'planet:mars', 'message': 'How could I compare this planet to Earth?'})
        settings = ('test-key', 'https://example.test/v1', 'test-model')
        with patch('learning.chat.model_settings', return_value=settings):
            with patch('learning.chat.model_reply', return_value='Which property will you compare first?') as provider:
                response = self.client.post(path, data, content_type='application/json')
                self.assertEqual(response.json()['mode'], 'live')
                self.assertEqual(provider.call_args.args[1]['persona'], 'Mars Rover')
            with patch('learning.chat.model_reply', side_effect=URLError('test timeout')):
                response = self.client.post(path, data, content_type='application/json')
                self.assertEqual(response.json()['mode'], 'practice')

@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class ArcadeCourseTests(TestCase):
    def test_all_course_topics_have_illustrated_lessons_and_valid_arcade_rounds(self):
        from .arcade_data import ARCADES
        from .chat import COURSES, tutor_context

        for subject, curriculum in COURSES.items():
            index = self.client.get(reverse(f'learning:{subject}'))
            expected_ids = set()
            for level, _, lessons in curriculum['levels']:
                for number, (title, *_) in enumerate(lessons, 1):
                    topic_id = f'{level}-{number}'
                    expected_ids.add(topic_id)
                    with self.subTest(subject=subject, topic=topic_id):
                        url = reverse(f'learning:{subject}_topic', args=[topic_id])
                        self.assertContains(index, url)
                        self.assertContains(index, f'id="{topic_id}"')
                        lesson = self.client.get(url)
                        self.assertContains(lesson, title)
                        self.assertContains(lesson, 'lesson-art.svg#')
                        self.assertEqual(tutor_context(f'{subject}:{topic_id}')['label'], title)
                        activity = lesson.context['lesson']['activity']
                        self.assertEqual(len(activity['rounds']), 3)
                        for question in (activity['check'], *activity['rounds']):
                            self.assertEqual(len(set(question[1:4])), 3)
            self.assertEqual(expected_ids, set(ARCADES[subject]))
            self.assertEqual(self.client.get(reverse(f'learning:{subject}_topic', args=['missing'])).status_code, 404)

@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class PlannerTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='planner')
        self.client.force_login(self.user)
        self.timetable = reverse('learning:timetable')
        self.board = reverse('learning:notices')

    def test_recurring_task_tracks_completion_per_date(self):
        self.client.post(self.timetable, {
            'title': 'Practise reading', 'day': '2026-12-04', 'repeat': 'daily', 'repeat_until': '2026-12-06',
        })
        task = TimetableTask.objects.get(owner=self.user)
        change = reverse('learning:change_task', args=[task.pk])
        for _ in range(2):
            self.client.post(change, {'day': '2026-12-05', 'action': 'complete'})
        self.assertEqual(TaskCompletion.objects.filter(task=task).count(), 1)
        self.assertContains(self.client.get(f'{self.timetable}?day=2026-12-05'), '1 of 1 complete')
        self.assertContains(self.client.get(f'{self.timetable}?day=2026-12-06'), '0 of 1 complete')
        self.assertNotContains(self.client.get(f'{self.timetable}?day=2026-12-07'), 'Practise reading')
        self.assertEqual(self.client.post(change, {'day': '2026-12-07', 'action': 'complete'}).status_code, 404)
        self.client.post(change, {'day': '2026-12-05', 'action': 'reopen'})
        self.assertFalse(TaskCompletion.objects.filter(task=task).exists())

    def test_weekday_and_weekly_repeats_and_end_date_validation(self):
        for title, repeat in [('Piano practice', 'weekdays'), ('Library club', 'weekly')]:
            self.client.post(self.timetable, {'title': title, 'day': '2026-12-04', 'repeat': repeat})
        saturday = self.client.get(f'{self.timetable}?day=2026-12-05')
        monday = self.client.get(f'{self.timetable}?day=2026-12-07')
        next_friday = self.client.get(f'{self.timetable}?day=2026-12-11')
        self.assertNotContains(saturday, 'Piano practice')
        self.assertContains(monday, 'Piano practice')
        self.assertNotContains(monday, 'Library club')
        self.assertContains(next_friday, 'Library club')
        response = self.client.post(self.timetable, {
            'title': 'Invalid date range', 'day': '2026-12-04', 'repeat': 'daily', 'repeat_until': '2026-12-03',
        })
        self.assertFormError(response.context['form'], 'repeat_until', 'Choose a date on or after the start date.')
        self.assertEqual(TimetableTask.objects.count(), 2)

    def test_notice_workflow_and_account_isolation(self):
        self.assertEqual(Client().get(self.board).status_code, 302)
        self.client.post(self.board, {
            'title': 'Science competition', 'category': 'competition', 'day': '2099-01-20',
            'start_time': '10:30', 'location': 'Main hall', 'notes': 'Bring a model',
        })
        notice = Notice.objects.get(owner=self.user)
        edit = reverse('learning:edit_notice', args=[notice.pk])
        change = reverse('learning:change_notice', args=[notice.pk])
        self.assertContains(self.client.get(self.board), 'Main hall')
        self.assertNotContains(self.client.get(f'{self.board}?category=test'), 'Science competition')
        self.client.post(edit, {'title': 'Astronomy competition', 'category': 'competition', 'day': '2099-01-21'})
        self.client.post(change, {'action': 'complete'})
        self.assertEqual([item.title for item in self.client.get(self.board).context['history']], ['Astronomy competition'])
        self.client.post(change, {'action': 'reopen'})
        self.assertEqual([item.title for item in self.client.get(self.board).context['upcoming']], ['Astronomy competition'])
        self.client.force_login(get_user_model().objects.create_user(username='another-planner'))
        self.assertNotContains(self.client.get(self.board), 'Astronomy competition')
        self.assertEqual(self.client.get(edit).status_code, 404)
        self.assertEqual(self.client.post(change, {'action': 'delete'}).status_code, 404)
        self.client.force_login(self.user)
        self.client.post(change, {'action': 'delete'})
        self.assertFalse(Notice.objects.exists())

@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class CalendarExportTests(TestCase):
    def test_private_feed_exports_both_planners_and_repeats(self):
        from .calendar_export import calendar_key

        owner = get_user_model().objects.create_user(username='calendar-user')
        other = get_user_model().objects.create_user(username='other-calendar-user')
        TimetableTask.objects.create(owner=owner, title='Read, then write', day='2026-12-05',
                                     repeat='weekdays', repeat_until='2026-12-09', start_time='09:00')
        Notice.objects.create(owner=owner, title='É' * 70, day='2026-12-07', location='Room A; upstairs',
                              notes='First line\nBEGIN:VEVENT')
        Notice.objects.create(owner=other, title='Other account', day='2026-12-07')
        download = reverse('learning:calendar_download')
        self.assertEqual(self.client.get(download).status_code, 302)
        feed = reverse('learning:calendar_feed', args=[owner.pk, calendar_key(owner)])
        response = self.client.get(feed)
        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response['Cache-Control'])
        self.assertTrue(all(len(line) <= 75 for line in response.content.split(b'\r\n')))
        content = response.content.decode().replace('\r\n ', '')
        self.assertIn('DTSTART:20261207T090000', content)
        self.assertIn('RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;UNTIL=20261209T090000', content)
        self.assertIn('DTSTART;VALUE=DATE:20261207', content)
        self.assertIn('SUMMARY:' + 'É' * 70, content)
        self.assertIn(r'SUMMARY:Read\, then write', content)
        self.assertIn(r'DESCRIPTION:First line\nBEGIN:VEVENT', content)
        self.assertIn(r'LOCATION:Room A\; upstairs', content)
        self.assertNotIn('Other account', content)
        self.assertEqual(self.client.get(feed.replace(str(owner.pk) + '/', str(other.pk) + '/', 1)).status_code, 404)
        self.client.force_login(owner)
        self.assertContains(self.client.get(reverse('learning:calendar_connect')), feed)
        self.assertIn('attachment', self.client.get(download)['Content-Disposition'])
        owner.set_password('a-new-secret-password')
        owner.save(update_fields=['password'])
        self.assertEqual(self.client.get(feed).status_code, 404)

@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class ScheduleTests(TestCase):
    def test_signed_in_sample_without_google_configuration(self):
        from unittest.mock import patch

        url = reverse('learning:schedule')
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(get_user_model().objects.create_user(username='sample-reader'))
        with patch('learning.schedule.configuration', return_value=None):
            response = self.client.get(url)
        self.assertContains(response, 'Sample schedule')
        self.assertContains(response, 'Moon phases worksheet')
        self.assertIn('no-store', response['Cache-Control'])

    def test_oauth_state_encrypted_session_data_and_account_isolation(self):
        from urllib.parse import parse_qs, urlsplit
        from unittest.mock import patch

        from cryptography.fernet import Fernet
        from django.utils import timezone
        from . import schedule as integration
        from .google_schedule import SCOPES

        first_user = get_user_model().objects.create_user(username='schedule-one')
        second_user = get_user_model().objects.create_user(username='schedule-two')
        second_browser = Client()
        self.client.force_login(first_user)
        second_browser.force_login(second_user)
        config = integration.GoogleConfig('client-id', 'client-secret', 'http://127.0.0.1/schedule/google/callback/',
                                          Fernet(Fernet.generate_key()))
        url = reverse('learning:schedule')
        callback = reverse('learning:schedule_callback')
        connect = reverse('learning:schedule_connect')

        with patch.object(integration, 'configuration', return_value=config), \
                patch.object(integration, 'token_request', return_value=('private-access', 3600, 'private-refresh')) as exchange:
            auth = self.client.post(connect)
            params = parse_qs(urlsplit(auth.url).query)
            self.assertEqual(set(params['scope'][0].split()), set(SCOPES))
            self.assertEqual(params['code_challenge_method'], ['S256'])
            query = {'state': params['state'][0], 'code': 'one-use'}
            second_browser.get(callback, query)
            exchange.assert_not_called()
            self.client.get(callback, query)
            exchange.assert_called_once()
            self.client.get(callback, query)
            exchange.assert_called_once()
            encrypted = self.client.session[integration.CONNECTION]
            self.assertNotIn('private-access', encrypted)
            self.assertNotIn('private-refresh', encrypted)
            self.assertNotIn(integration.CONNECTION, second_browser.session)

            item = {'title': 'First account private event', 'kind': 'Calendar event', 'when': timezone.now()}
            deadline = {'title': 'First account deadline', 'kind': 'Classroom deadline', 'when': timezone.now()}
            with patch.object(integration, 'calendar_events', return_value=[item]) as calendar, \
                    patch.object(integration, 'classroom_deadlines', return_value=[deadline]):
                private_page = self.client.get(url)
                self.assertContains(private_page, item['title'])
                self.assertContains(private_page, deadline['title'])
                self.assertNotContains(private_page, 'private-access')
                self.assertNotContains(second_browser.get(url), item['title'])
                calendar.assert_called_once()
                self.assertEqual(calendar.call_args.args[0], 'private-access')

            with patch.object(integration, 'google_json') as revoke:
                self.client.post(reverse('learning:schedule_disconnect'))
            revoke.assert_called_once_with(integration.REVOKE_URL, form={'token': 'private-refresh'})
            self.assertNotIn(integration.CONNECTION, self.client.session)

    def test_classroom_uses_student_courses_pagination_and_utc_deadlines(self):
        from datetime import datetime, timedelta, timezone
        from unittest.mock import patch

        from .google_schedule import classroom_deadlines

        now = datetime(2026, 12, 6, 9, tzinfo=timezone.utc)
        pages = [
            {'courses': [{'id': '101', 'name': 'Science'}]},
            {'courseWork': [{'title': 'No deadline'}], 'nextPageToken': 'second'},
            {'courseWork': [{'title': 'Planet report', 'dueDate': {'year': 2026, 'month': 12, 'day': 7},
                             'dueTime': {'hours': 3}}]},
        ]
        with patch('learning.google_schedule.google_json', side_effect=pages) as fetch:
            items = list(classroom_deadlines('token', now, now + timedelta(days=30)))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['when'], datetime(2026, 12, 7, 3, tzinfo=timezone.utc))
        self.assertIn('studentId=me', fetch.call_args_list[0].args[0])
        self.assertIn('pageToken=second', fetch.call_args.args[0])

class LeagueLeaderboardTests(TestCase):
    def test_leagues_cap_membership_and_separate_rankings(self):
        from django.contrib.auth import get_user_model
        from django.test import Client
        from django.urls import reverse

        from .models import LeagueMember

        users = [get_user_model().objects.create_user(username=f'league-private-{i}') for i in range(26)]
        members = [LeagueMember.objects.create(user=user) for user in users]
        self.client.force_login(users[0])
        board = reverse('learning:leaderboard')
        self.assertEqual(Client().get(board).status_code, 302)
        with override_settings(STORAGES={
            'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
            'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
        }):
            first = self.client.get(board)
            self.assertEqual(first.context['league'], 'Quartz')
            self.assertEqual(len(first.context['rows']), 25)
            self.assertNotContains(first, users[1].username)
            self.assertNotIn(members[-1].pk, [row['member_id'] for row in first.context['rows']])
            self.client.force_login(users[-1])
            second = self.client.get(board)
            self.assertEqual(second.context['league'], 'Neon')
            self.assertEqual(len(second.context['rows']), 1)

    def test_sync_is_opt_in_bounded_and_repeat_safe(self):
        from django.contrib.auth import get_user_model
        from django.urls import reverse

        from .models import LeagueMember

        user = get_user_model().objects.create_user(username='league-first')
        self.client.force_login(user)
        sync = reverse('learning:league_progress')
        key = 'english:foundations-1'
        self.assertEqual(self.client.post(sync, {key: [2, 0]}, content_type='application/json').status_code, 403)
        self.client.post(reverse('learning:league_join'))
        for payload in [{key: [2, 0]}, {key: [3, 2]}, {key: [2, 0]}]:
            self.assertEqual(self.client.post(sync, payload, content_type='application/json').status_code, 200)
        self.assertEqual(self.client.post(sync, {key: [99, 0]}, content_type='application/json').status_code, 400)
        self.assertEqual(LeagueMember.objects.get(user=user).progress, {key: [3, 2]})
        self.client.post(reverse('learning:league_leave'))
        self.assertEqual(self.client.post(sync, {key: [3, 3]}, content_type='application/json').status_code, 403)
        self.assertFalse(LeagueMember.objects.get(user=user).visible)
