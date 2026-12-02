from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import TimetableTask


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
