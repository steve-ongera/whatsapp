#!/usr/bin/env python
"""
WhatsApp Clone Data Seeding Script
Save this file as: management/commands/seed_data.py

Run with: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from datetime import timedelta
import random
from faker import Faker

from whatsapp.models import User, Chat, Message, Status, Community, CommunityGroup, Call, MessageRead, TypingIndicator

fake = Faker()

class Command(BaseCommand):
    help = 'Seed database with sample WhatsApp data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--users',
            type=int,
            default=20,
            help='Number of users to create',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            self.clear_data()

        self.stdout.write('Creating users...')
        users = self.create_users(options['users'])
        
        self.stdout.write('Creating private chats...')
        private_chats = self.create_private_chats(users)
        
        self.stdout.write('Creating group chats...')
        group_chats = self.create_group_chats(users)
        
        self.stdout.write('Creating messages...')
        self.create_messages(users, private_chats + group_chats)
        
        self.stdout.write('Creating statuses...')
        self.create_statuses(users)
        
        self.stdout.write('Creating communities...')
        communities = self.create_communities(users)
        
        self.stdout.write('Creating calls...')
        self.create_calls(users)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully seeded database with {len(users)} users, '
                f'{len(private_chats + group_chats)} chats, and related data!'
            )
        )

    def clear_data(self):
        """Clear all existing data"""
        models_to_clear = [
            TypingIndicator, MessageRead, Call, CommunityGroup, 
            Community, Status, Message, Chat, User
        ]
        
        for model in models_to_clear:
            model.objects.all().delete()

    def create_users(self, count=20):
        """Create realistic users with Kenyan names and phone numbers"""
        
        # Kenyan names
        kenyan_names = [
            ('John', 'Kamau'), ('Mary', 'Wanjiku'), ('Peter', 'Otieno'), 
            ('Grace', 'Akinyi'), ('David', 'Mwangi'), ('Faith', 'Nyong\'o'),
            ('James', 'Kipchoge'), ('Sarah', 'Wairimu'), ('Michael', 'Ochieng'),
            ('Catherine', 'Njeri'), ('Robert', 'Kiprotich'), ('Agnes', 'Wambui'),
            ('Joseph', 'Mutua'), ('Jane', 'Cherop'), ('Francis', 'Nganga'),
            ('Lucy', 'Waweru'), ('Samuel', 'Kiptoo'), ('Ruth', 'Muthoni'),
            ('Daniel', 'Omondi'), ('Esther', 'Jepkoech'), ('Brian', 'Macharia'),
            ('Mercy', 'Wanjala'), ('Emmanuel', 'Kibet'), ('Joyce', 'Mbugua'),
            ('Patrick', 'Okello'), ('Rose', 'Chepng\'etich'), ('Charles', 'Githae'),
            ('Elizabeth', 'Koech'), ('Anthony', 'Njoroge'), ('Beatrice', 'Wafula'),
            ('Victor', 'Langat'), ('Margaret', 'Mukami'), ('Dennis', 'Owino'),
            ('Hannah', 'Jemutai'), ('Kevin', 'Mutinda'), ('Carol', 'Wairimu'),
            ('George', 'Kipruto'), ('Stella', 'Naserian'), ('Andrew', 'Mburu'),
            ('Priscilla', 'Jebet')
        ]
        
        users = []
        status_messages = [
            "Hey there! I am using WhatsApp.",
            "Busy at work 💼",
            "Available for chat 😊",
            "At the gym 💪",
            "Hakuna Matata! 🦁",
            "Living my best life ✨",
            "Currently unavailable",
            "Happy and blessed 🙏",
            "Jambo! How are you?",
            "Working from home 🏠",
            "Out with family 👨‍👩‍👧‍👦",
            "Enjoying Nairobi life 🌆",
            "Coffee time ☕",
            "Weekend vibes 🌴"
        ]
        
        # Generate Kenyan phone numbers
        def generate_kenyan_phone():
            prefixes = ['254701', '254702', '254703', '254704', '254705', 
                       '254706', '254707', '254708', '254709', '254710',
                       '254711', '254712', '254713', '254714', '254715',
                       '254720', '254721', '254722', '254723', '254724',
                       '254725', '254726', '254727', '254728', '254729']
            return f"{random.choice(prefixes)}{random.randint(100000, 999999)}"
        
        for i in range(count):
            if i < len(kenyan_names):
                first_name, last_name = kenyan_names[i]
            else:
                first_name = fake.first_name()
                last_name = fake.last_name()
            
            username = f"{first_name.lower()}{last_name.lower()}{random.randint(1, 999)}"
            email = f"{username}@example.com"
            phone_number = generate_kenyan_phone()
            
            user = User.objects.create(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                password=make_password('password123'),
                status_message=random.choice(status_messages),
                is_online=random.choice([True, False]),
                last_seen=fake.date_time_between(start_date='-1d', end_date='now', tzinfo=timezone.get_current_timezone())
            )
            users.append(user)
        
        return users

    def create_private_chats(self, users):
        """Create private chats between users"""
        private_chats = []
        
        # Create 15-20 private chats
        for _ in range(random.randint(15, 20)):
            user1, user2 = random.sample(users, 2)
            
            # Check if chat already exists
            from django.db import models
            existing_chat = Chat.objects.filter(
                chat_type='private',
                participants__in=[user1, user2]
            ).annotate(
                participant_count=models.Count('participants')
            ).filter(participant_count=2)
            
            if not existing_chat.exists():
                chat = Chat.objects.create(
                    chat_type='private',
                    created_at=fake.date_time_between(start_date='-30d', end_date='now', tzinfo=timezone.get_current_timezone())
                )
                chat.participants.add(user1, user2)
                private_chats.append(chat)
        
        return private_chats

    def create_group_chats(self, users):
        """Create group chats"""
        group_chats = []
        
        group_names = [
            "Family Group", "Office Team", "Friends Forever", "College Mates",
            "Weekend Warriors", "Book Club", "Football Fans", "Travel Buddies",
            "Fitness Group", "Neighborhood Watch", "Study Group", "Work Project",
            "Nairobi Foodies", "Tech Enthusiasts", "Photography Club"
        ]
        
        for i in range(8):  # Create 8 group chats
            group_name = random.choice(group_names)
            group_names.remove(group_name)  # Avoid duplicates
            
            chat = Chat.objects.create(
                chat_type='group',
                name=group_name,
                description=f"Welcome to {group_name}! Let's stay connected.",
                created_at=fake.date_time_between(start_date='-60d', end_date='now', tzinfo=timezone.get_current_timezone())
            )
            
            # Add 3-8 participants
            participants = random.sample(users, random.randint(3, 8))
            chat.participants.add(*participants)
            
            # Add 1-2 admins
            admins = random.sample(participants, random.randint(1, min(2, len(participants))))
            chat.admins.add(*admins)
            
            group_chats.append(chat)
        
        return group_chats

    def create_messages(self, users, chats):
        """Create realistic messages in chats"""
        
        # Sample messages for different contexts
        casual_messages = [
            "Hey! How are you doing?", "What's up?", "Good morning!",
            "How was your day?", "See you later!", "Thanks!", "You're welcome!",
            "LOL that's funny 😂", "Sounds good to me", "I'm on my way",
            "Let me know when you're free", "Have a great day!",
            "Did you see the news?", "What time works for you?",
            "I'm running a bit late", "No worries!", "Absolutely!",
            "That sounds amazing", "I miss you", "Take care!",
            "Congratulations! 🎉", "Happy birthday! 🎂", "Good luck!",
            "How's the weather?", "Traffic is crazy today",
            "Jambo! Habari yako?", "Sawa sawa", "Asante sana",
            "Let's meet at Town House", "See you at Westgate",
            "Matatu fare has increased again", "TGIF! 🍻"
        ]
        
        work_messages = [
            "Can we schedule a meeting?", "The project is going well",
            "I'll send the report by EOD", "Great work on the presentation!",
            "Let's discuss this in the office", "Deadline is next Friday",
            "I'll review the documents", "Meeting at 2 PM confirmed",
            "Can you share the files?", "Working from home today"
        ]
        
        family_messages = [
            "Dinner is ready!", "Don't forget to call grandma",
            "Pick up milk on your way home", "Love you too ❤️",
            "The kids are sleeping", "How was school today?",
            "We're proud of you", "Family dinner this Sunday",
            "Uncle John is visiting", "Happy anniversary! 💕"
        ]
        
        group_messages = [
            "Hey everyone!", "Who's joining for lunch?",
            "Meeting postponed to tomorrow", "Great job team! 👏",
            "Anyone free this weekend?", "Let's plan a trip",
            "Thanks for organizing this", "See you all soon!",
            "Happy to be part of this group", "Any updates on the project?"
        ]
        
        for chat in chats:
            participants = list(chat.participants.all())
            if not participants:
                continue
                
            # Determine message type based on chat
            if chat.chat_type == 'group':
                message_pool = group_messages + casual_messages
            else:
                # Check if it's likely a family/work chat based on names
                participant_names = [p.first_name.lower() for p in participants]
                if any(name in ['mom', 'dad', 'family'] for name in participant_names):
                    message_pool = family_messages + casual_messages
                else:
                    message_pool = casual_messages + work_messages
            
            # Create 5-50 messages per chat
            message_count = random.randint(5, 50)
            
            for i in range(message_count):
                sender = random.choice(participants)
                content = random.choice(message_pool)
                
                # Add some variation to messages
                if random.random() < 0.1:  # 10% chance of emoji reaction
                    content += random.choice([' 👍', ' ❤️', ' 😊', ' 🔥', ' 💯'])
                
                # Create timestamp within last 30 days
                timestamp = fake.date_time_between(
                    start_date='-30d', 
                    end_date='now', 
                    tzinfo=timezone.get_current_timezone()
                )
                
                message = Message.objects.create(
                    chat=chat,
                    sender=sender,
                    content=content,
                    message_type='text',
                    timestamp=timestamp
                )
                
                # Mark some messages as read
                if random.random() < 0.7:  # 70% chance message is read
                    for participant in participants:
                        if participant != sender:
                            MessageRead.objects.create(
                                message=message,
                                user=participant,
                                read_at=timestamp + timedelta(minutes=random.randint(1, 60))
                            )
            
            # Update chat's updated_at to match last message
            if chat.messages.exists():
                last_message = chat.messages.last()
                chat.updated_at = last_message.timestamp
                chat.save()

    def create_statuses(self, users):
        """Create status updates for users"""
        
        status_contents = [
            "Good morning Nairobi! ☀️",
            "Coffee break ☕",
            "Traffic jam on Uhuru Highway 🚗",
            "Beautiful sunset at Karura Forest 🌅",
            "Weekend plans loading... 📅",
            "Grateful for another day 🙏",
            "Work mode: ON 💼",
            "Family time is the best time 👨‍👩‍👧‍👦",
            "Exploring new places in the city 🏙️",
            "Lunch at Java House ☕🥪",
            "Watching the game tonight 🏈",
            "Reading a good book 📚",
            "Gym session completed 💪",
            "Cooking something special 👨‍🍳",
            "Missing the coast 🏖️"
        ]
        
        colors = ['#075e54', '#25d366', '#34b7f1', '#8B5CF6', '#EF4444', '#F59E0B', '#10B981']
        
        # 60% of users have at least one status
        for user in random.sample(users, int(len(users) * 0.6)):
            # Each user has 1-3 statuses
            for _ in range(random.randint(1, 3)):
                created_time = fake.date_time_between(
                    start_date='-1d', 
                    end_date='now', 
                    tzinfo=timezone.get_current_timezone()
                )
                
                status = Status.objects.create(
                    user=user,
                    content=random.choice(status_contents),
                    status_type='text',
                    background_color=random.choice(colors),
                    created_at=created_time,
                    expires_at=created_time + timedelta(hours=24)
                )
                
                # Add viewers (other users who viewed the status)
                viewers = random.sample(
                    [u for u in users if u != user], 
                    random.randint(0, min(10, len(users) - 1))
                )
                status.viewers.add(*viewers)

    def create_communities(self, users):
        """Create communities with groups"""
        
        community_data = [
            {
                'name': 'Nairobi Tech Hub',
                'description': 'A community for tech enthusiasts in Nairobi',
                'groups': ['General Discussion', 'Job Opportunities', 'Tech News']
            },
            {
                'name': 'University Alumni',
                'description': 'Stay connected with your university friends',
                'groups': ['Class of 2020', 'Events', 'Networking']
            },
            {
                'name': 'Fitness Kenya',
                'description': 'Health and fitness community',
                'groups': ['Workout Tips', 'Nutrition', 'Running Club']
            },
            {
                'name': 'Entrepreneurship Network',
                'description': 'Supporting local entrepreneurs',
                'groups': ['Business Ideas', 'Funding', 'Success Stories']
            }
        ]
        
        communities = []
        
        for comm_data in community_data:
            creator = random.choice(users)
            
            community = Community.objects.create(
                name=comm_data['name'],
                description=comm_data['description'],
                created_by=creator,
                created_at=fake.date_time_between(start_date='-90d', end_date='-30d', tzinfo=timezone.get_current_timezone())
            )
            
            # Add admins (including creator)
            admins = random.sample(users, random.randint(2, 4))
            if creator not in admins:
                admins.append(creator)
            community.admins.add(*admins)
            
            # Add members
            members = random.sample(users, random.randint(10, 15))
            community.members.add(*members)
            
            # Create groups within community
            for group_name in comm_data['groups']:
                group_chat = Chat.objects.create(
                    chat_type='group',
                    name=group_name,
                    description=f"{group_name} - Part of {community.name}",
                    created_at=community.created_at + timedelta(days=random.randint(1, 7))
                )
                
                # Add some community members to the group
                group_members = random.sample(members, random.randint(5, len(members)))
                group_chat.participants.add(*group_members)
                group_chat.admins.add(*[admin for admin in admins if admin in group_members])
                
                CommunityGroup.objects.create(
                    community=community,
                    chat=group_chat
                )
            
            communities.append(community)
        
        return communities

    def create_calls(self, users):
        """Create call history"""
        
        calls = []
        
        # Create 30-50 calls
        for _ in range(random.randint(30, 50)):
            caller, receiver = random.sample(users, 2)
            
            call_type = random.choice(['voice', 'video'])
            status = random.choice(['answered', 'missed', 'ended'])
            
            started_at = fake.date_time_between(
                start_date='-7d', 
                end_date='now', 
                tzinfo=timezone.get_current_timezone()
            )
            
            call = Call.objects.create(
                caller=caller,
                receiver=receiver,
                call_type=call_type,
                status=status,
                started_at=started_at
            )
            
            # If call was answered, add duration and end time
            if status in ['answered', 'ended']:
                duration_seconds = random.randint(30, 3600)  # 30 seconds to 1 hour
                call.duration = timedelta(seconds=duration_seconds)
                call.ended_at = started_at + call.duration
                call.save()
            
            calls.append(call)
        
        return calls

    def create_sample_admin_user(self):
        """Create a sample admin user for testing"""
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@whatsapp.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'phone_number': '254700000000',
                'password': make_password('admin123'),
                'is_staff': True,
                'is_superuser': True,
                'status_message': "WhatsApp Administrator",
                'is_online': True
            }
        )
        
        if created:
            self.stdout.write(f'Created admin user: admin/admin123')
        else:
            self.stdout.write('Admin user already exists')
        
        return admin_user

# Additional utility function to run the script
def seed_database():
    """Utility function to seed the database"""
    command = Command()
    command.handle(users=25, clear=True)