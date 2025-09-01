# WhatsApp Clone - Django Web Application

A feature-rich WhatsApp clone built with Django, featuring real-time messaging, status updates, communities, voice/video calls, and an authentic WhatsApp-style UI.

**Developer:** Steve Ongera  
**Version:** 1.0.0  
**Framework:** Django 5.2.4  
**Database:** SQLite (Development) / PostgreSQL (Production)

## 📱 Features

### 🔐 Authentication System
- **User Registration** with profile pictures and phone numbers
- **Login/Logout** with session management
- **Custom User Model** extending Django's AbstractUser
- **Profile Management** with status messages and online indicators

### 💬 Chat Features
- **Private Messaging** between users
- **Group Chats** with admin management
- **Real-time Typing Indicators**
- **Message Read Receipts** with timestamps
- **File Sharing** (images, videos, audio, documents)
- **Message Replies** and threading
- **WhatsApp-style Message Bubbles**

### 📸 Status Updates
- **24-hour Status Stories** with auto-expiry
- **Text/Image/Video Status** support
- **Custom Background Colors** for text status
- **Status Viewers** tracking
- **Delete Own Status** functionality

### 👥 Communities
- **Create Communities** with descriptions
- **Community Groups** management
- **Admin/Member Roles**
- **Group Creation** within communities

### 📞 Call Features
- **Voice/Video Call History**
- **Call Status Tracking** (answered, missed, ended)
- **Call Duration** recording
- **Recent Calls** list

### 🎨 UI/UX Features
- **WhatsApp-inspired Design** with authentic colors
- **Responsive Layout** for mobile and desktop
- **WhatsApp-style Flash Messages** with sliding animations
- **Real-time Updates** simulation
- **Bootstrap 5** integration
- **Bootstrap Icons** for consistent iconography

## 🛠️ Technical Stack

- **Backend:** Django 5.2.4
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Database:** SQLite (development), PostgreSQL (production ready)
- **File Storage:** Django FileField with media handling
- **Authentication:** Django's built-in auth system
- **Real-time Features:** JavaScript with auto-refresh (WebSocket ready)

## 📋 Prerequisites

- Python 3.8+
- pip (Python package installer)
- Virtual environment (recommended)
- Git

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/steveongera/whatsapp-clone.git
cd whatsapp-clone
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python -m venv whatsapp_env

# Activate virtual environment
# On macOS/Linux:
source whatsapp_env/bin/activate
# On Windows:
whatsapp_env\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### 5. Database Setup
```bash
# Create and apply migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (admin)
python manage.py createsuperuser
```

### 6. Seed Sample Data
```bash
# Generate realistic sample data
python manage.py seed_data --users 25 --clear
```

### 7. Collect Static Files
```bash
python manage.py collectstatic
```

### 8. Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

## 📁 Project Structure

```
whatsapp_project/
├── whatsapp_project/           # Main project directory
│   ├── settings.py            # Django settings
│   ├── urls.py               # Main URL configuration
│   ├── wsgi.py               # WSGI application
│   └── asgi.py               # ASGI application (for WebSocket)
├── whatsapp/                  # Main app directory
│   ├── models.py             # Database models
│   ├── views.py              # View functions/classes
│   ├── urls.py               # App URL patterns
│   ├── forms.py              # Django forms
│   ├── admin.py              # Django admin configuration
│   ├── management/           # Custom management commands
│   │   └── commands/
│   │       └── seed_data.py  # Data seeding script
│   └── migrations/           # Database migrations
├── templates/                # HTML templates
│   ├── base.html            # Base template with WhatsApp styling
│   ├── registration/        # Authentication templates
│   │   ├── login.html
│   │   └── register.html
│   ├── chats/              # Chat-related templates
│   ├── status/             # Status-related templates
│   ├── communities/        # Community templates
│   ├── calls/              # Call history templates
│   └── users/              # User search templates
├── static/                 # Static files (CSS, JS, images)
├── media/                  # User uploaded files
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
└── README.md              # This file
```

## 🗃️ Database Models

### User Model
- Extended Django's AbstractUser
- Fields: phone_number, profile_picture, status_message, last_seen, is_online
- Relationships: blocked_users (many-to-many)

### Chat Model
- Types: private, group
- Fields: name, description, participants, admins
- UUID primary key for security

### Message Model
- Types: text, image, video, audio, document
- Fields: content, file, timestamp, is_read
- Relationships: chat, sender, reply_to

### Status Model
- Types: text, image, video
- Auto-expiry after 24 hours
- Fields: content, file, background_color, viewers

### Community Model
- Fields: name, description, picture, members, admins
- Relationship with CommunityGroup for nested groups

### Call Model
- Types: voice, video
- Status tracking: incoming, outgoing, missed, answered, ended
- Duration calculation

## 🎨 UI Components

### WhatsApp-Style Flash Messages
- Sliding animations from screen edge
- Auto-dismiss with progress bar
- Multiple message types with contextual colors
- Mobile-responsive design

### Chat Interface
- Message bubbles with sent/received styling
- Typing indicators
- Read receipts
- File attachment support

### Status Cards
- Circular profile pictures with status rings
- 24-hour countdown
- Viewer count display

## 📱 Usage Guide

### For Users
1. **Register** with phone number and profile picture
2. **Search Users** to start conversations
3. **Create Groups** and invite participants
4. **Post Status** updates (text, image, video)
5. **Join Communities** and participate in groups
6. **Make Calls** and track call history

### For Administrators
1. Access Django Admin at `/admin/`
2. Manage users, chats, and content
3. Monitor community activities
4. View system statistics

## 🔧 Development Commands

### Database Operations
```bash
# Create new migration
python manage.py makemigrations whatsapp

# Apply migrations
python manage.py migrate

# Reset database
python manage.py flush
```

### Data Management
```bash
# Seed sample data
python manage.py seed_data --users 50

# Clear and reseed
python manage.py seed_data --clear --users 30

# Create admin user
python manage.py createsuperuser
```

### Development Utilities
```bash
# Run development server
python manage.py runserver 0.0.0.0:8000

# Collect static files
python manage.py collectstatic --noinput

# Check for issues
python manage.py check
```

## 🌐 Deployment

### Production Settings
1. Set `DEBUG = False`
2. Configure `ALLOWED_HOSTS`
3. Set up PostgreSQL database
4. Configure static file serving
5. Set up HTTPS
6. Configure media file storage (AWS S3, etc.)

### Environment Variables
```env
SECRET_KEY=production-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgresql://user:password@localhost:5432/whatsapp_db
STATIC_URL=/static/
MEDIA_URL=/media/
```

### Deployment Platforms
- **Heroku:** Ready for deployment with Procfile
- **DigitalOcean App Platform:** Compatible
- **AWS EC2:** Full control deployment
- **Railway:** Simple deployment option

## 🧪 Testing

### Run Tests
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test whatsapp

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Sample Test Data
Use the seed_data command to generate realistic test data:
- 25+ Kenyan users with authentic names
- Private and group chats
- Message conversations
- Status updates
- Community structures
- Call history

## 🔒 Security Features

- **CSRF Protection** enabled
- **XSS Prevention** with template escaping
- **SQL Injection Protection** via Django ORM
- **Secure File Uploads** with validation
- **UUID Primary Keys** for model security
- **User Authentication** required for all features

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Follow Django best practices
- Write tests for new features
- Update documentation
- Use consistent coding style
- Add meaningful commit messages

## 📝 API Endpoints

### Authentication
- `/login/` - User login
- `/register/` - User registration
- `/logout/` - User logout

### Chat Features
- `/chats/` - Chat list
- `/chat/<uuid:chat_id>/` - Chat detail
- `/create-group/` - Create group chat
- `/user-search/` - Search users

### Status Features
- `/status/` - Status list
- `/create-status/` - Create status
- `/status/<uuid:status_id>/` - View status

### Communities
- `/communities/` - Community list
- `/create-community/` - Create community
- `/community/<uuid:community_id>/` - Community detail

### Calls
- `/calls/` - Call history

## 🐛 Known Issues

1. **Real-time messaging** currently uses auto-refresh (WebSocket implementation planned)
2. **File upload size** limited to Django's default settings
3. **Call functionality** is UI-only (actual calling requires WebRTC)

## 🚧 Future Enhancements

### Planned Features
- **WebSocket Integration** for real-time messaging
- **WebRTC Implementation** for actual voice/video calls
- **Push Notifications** for mobile
- **Message Encryption** for security
- **Advanced Search** functionality
- **Message Reactions** and emojis
- **Dark Mode** theme
- **Multi-language Support**

### Performance Improvements
- **Database Optimization** with indexing
- **Caching Layer** with Redis
- **CDN Integration** for media files
- **API Rate Limiting**

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Steve Ongera**
- Email: steveongera@example.com
- GitHub: [@steveongera](https://github.com/steveongera)
- LinkedIn: [Steve Ongera](https://linkedin.com/in/steveongera)

## 🙏 Acknowledgments

- Django framework and community
- Bootstrap team for UI components
- WhatsApp for design inspiration
- Contributors and testers

## 📞 Support

For support and questions:
- Open an issue on GitHub
- Email: steveongera@example.com
- Documentation: Check the `/docs` folder

---

**⭐ If you find this project useful, please give it a star on GitHub!**