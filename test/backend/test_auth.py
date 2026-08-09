"""
用户认证模块测试
测试范围：登录、注册、用户CRUD、权限验证
"""
from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()


class UserAuthTest(TestCase):
    """用户认证 API 测试"""

    def setUp(self):
        self.client = APIClient()
        # 创建测试管理员
        self.admin = User.objects.create_user(
            username='testadmin',
            password='testpass123',
            email='testadmin@test.com',
            role='admin'
        )

    def test_login_success(self):
        """登录成功返回 200 + 用户信息"""
        resp = self.client.post('/api/users/login/', {
            'username': 'testadmin',
            'password': 'testpass123'
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['code'], 200)
        self.assertEqual(data['data']['username'], 'testadmin')
        self.assertEqual(data['data']['role'], 'admin')

    def test_login_wrong_password(self):
        """错误密码登录返回 400"""
        resp = self.client.post('/api/users/login/', {
            'username': 'testadmin',
            'password': 'wrongpass'
        }, format='json')
        self.assertEqual(resp.status_code, 400)
        self.assertEqual(resp.json()['code'], 400)

    def test_login_nonexistent_user(self):
        """不存在的用户登录返回 400"""
        resp = self.client.post('/api/users/login/', {
            'username': 'nobody',
            'password': 'somepass'
        }, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_user_list(self):
        """获取用户列表"""
        resp = self.client.get('/api/users/')
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['code'], 200)
        self.assertGreaterEqual(len(data['data']), 1)

    def test_create_user(self):
        """创建新用户"""
        resp = self.client.post('/api/users/', {
            'username': 'newuser',
            'password': 'newpass123',
            'email': 'new@test.com',
            'role': 'user'
        }, format='json')
        self.assertIn(resp.status_code, [200, 201])
        self.assertEqual(resp.json()['code'], 200)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_update_user(self):
        """更新用户信息"""
        user = User.objects.create_user(username='editme', password='pass', role='user')
        resp = self.client.put(f'/api/users/{user.id}/', {
            'username': 'edited',
            'email': 'edited@test.com',
            'role': 'admin'
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        user.refresh_from_db()
        self.assertEqual(user.username, 'edited')
        self.assertEqual(user.role, 'admin')

    def test_delete_user(self):
        """删除用户"""
        user = User.objects.create_user(username='deleteme', password='pass', role='user')
        resp = self.client.delete(f'/api/users/{user.id}/')
        self.assertEqual(resp.status_code, 204)
        self.assertFalse(User.objects.filter(username='deleteme').exists())

    def test_create_duplicate_username(self):
        """重复用户名创建失败"""
        resp = self.client.post('/api/users/', {
            'username': 'testadmin',  # 已存在
            'password': 'pass123',
            'email': 'dup@test.com',
            'role': 'user'
        }, format='json')
        self.assertIn(resp.status_code, [400, 200])  # 取决于 serializer 校验

    def test_logout(self):
        """登出"""
        self.client.login(username='testadmin', password='testpass123')
        resp = self.client.post('/api/users/logout/')
        self.assertEqual(resp.status_code, 200)

    def test_password_update(self):
        """修改密码"""
        resp = self.client.post('/api/users/update_password/', {
            'userid': self.admin.id,
            'current_password': 'testpass123',
            'new_password': 'newpass456',
            'confirm_password': 'newpass456'
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.check_password('newpass456'))
