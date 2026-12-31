from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Choice, Course, Enrollment, Question, Submission


class ExamTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(name='Django', description='d')
        self.right, self.wrong = [], []
        for i in range(2):
            question = Question.objects.create(
                course=self.course, content=f'q{i}', grade=50)
            self.right.append(Choice.objects.create(
                question=question, content='ok', is_correct=True))
            self.wrong.append(Choice.objects.create(
                question=question, content='no'))
        self.learner = User.objects.create_user('learner', password='pw')
        self.other = User.objects.create_user('other', password='pw')
        Enrollment.objects.create(user=self.learner, course=self.course)
        self.detail_url = reverse(
            'onlinecourse:course_details', args=(self.course.id,))

    def submit(self, choices):
        url = reverse('onlinecourse:submit', args=(self.course.id,))
        return self.client.post(
            url, {f'choice_{c.id}': c.id for c in choices}, follow=True)

    def test_grade(self):
        self.client.force_login(self.learner)
        self.assertEqual(self.submit(self.right).context['grade'], 100)
        self.assertEqual(
            self.submit(self.right + self.wrong[:1]).context['grade'], 50)

    def test_exam_only_shown_to_enrolled_users(self):
        self.client.force_login(self.learner)
        self.assertContains(self.client.get(self.detail_url), 'Start Exam')
        self.client.force_login(self.other)
        response = self.client.get(self.detail_url)
        self.assertNotContains(response, 'Start Exam')
        self.assertContains(response, 'Enroll to take the exam')

    def test_submit_requires_enrollment(self):
        self.client.force_login(self.other)
        self.assertRedirects(self.submit(self.right), self.detail_url)
        self.client.logout()
        self.assertRedirects(
            self.submit(self.right), reverse('onlinecourse:login'))
        self.assertEqual(Submission.objects.count(), 0)

    def test_result_only_visible_to_its_owner(self):
        self.client.force_login(self.learner)
        self.submit(self.right)
        url = reverse('onlinecourse:exam_result',
                      args=(self.course.id, Submission.objects.get().id))
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.logout()
        self.assertRedirects(
            self.client.get(url), reverse('onlinecourse:login'))
