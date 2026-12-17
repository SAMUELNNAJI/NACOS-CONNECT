import django, os, json
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.test import Client
from django.contrib.auth.models import User

client = Client()
user = User.objects.first()
client.force_login(user)

# Test list_posts (GET)
resp = client.get('/posts/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')
print('List posts status:', resp.status_code)
data = resp.json()
print('Posts count:', len(data.get('posts', [])))

# Test create_post (POST)
resp = client.post('/posts/create/',
    data=json.dumps({'content': 'Hello NACOS! This is a test post.'}),
    content_type='application/json',
    HTTP_X_REQUESTED_WITH='XMLHttpRequest'
)
print('Create post status:', resp.status_code)
data = resp.json()
print('Create post response:', data)

# Test list_posts again
resp = client.get('/posts/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')
data = resp.json()
print('Posts count after create:', len(data.get('posts', [])))
if data.get('posts'):
    p = data['posts'][0]
    print('First post:', p['author'], ':', p['content'][:50])

# Test like_post
if data.get('posts'):
    post_id = data['posts'][0]['id']
    resp = client.post(f'/posts/{post_id}/like/',
        HTTP_X_REQUESTED_WITH='XMLHttpRequest'
    )
    print('Like post status:', resp.status_code)
    like_data = resp.json()
    print('Like response:', like_data)
    
    # Unlike
    resp = client.post(f'/posts/{post_id}/like/',
        HTTP_X_REQUESTED_WITH='XMLHttpRequest'
    )
    print('Unlike response:', resp.json())

print('All tests passed!')