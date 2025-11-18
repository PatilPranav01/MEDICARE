from django.core.management.base import BaseCommand
from django.utils import timezone
from appointments.models import User, Specialty, ProviderProfile, PatientProfile, Availability
from datetime import time
import random


class Command(BaseCommand):
    help = 'Populate database with dummy data for testing'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Starting data population...')
        
        specialties_data = [
            ('Cardiology', 'Heart and cardiovascular system specialists'),
            ('Dermatology', 'Skin, hair, and nail specialists'),
            ('Pediatrics', 'Medical care for infants, children, and adolescents'),
            ('Orthopedics', 'Musculoskeletal system specialists'),
            ('Neurology', 'Brain and nervous system specialists'),
            ('Oncology', 'Cancer treatment specialists'),
            ('Psychiatry', 'Mental health specialists'),
            ('Ophthalmology', 'Eye and vision specialists'),
            ('ENT (Otolaryngology)', 'Ear, nose, and throat specialists'),
            ('General Practice', 'Primary care physicians'),
            ('Gastroenterology', 'Digestive system specialists'),
            ('Endocrinology', 'Hormone and metabolism specialists'),
            ('Pulmonology', 'Respiratory system specialists'),
            ('Rheumatology', 'Autoimmune and joint disease specialists'),
            ('Urology', 'Urinary tract and male reproductive system specialists'),
        ]
        
        self.stdout.write('Creating specialties...')
        specialties = []
        for name, description in specialties_data:
            specialty, created = Specialty.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )
            specialties.append(specialty)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created specialty: {name}'))
        
        self.stdout.write('Creating provider users...')
        provider_names = [
            ('Sarah', 'Johnson'), ('Michael', 'Chen'), ('Emily', 'Rodriguez'),
            ('David', 'Patel'), ('Jessica', 'Williams'), ('Robert', 'Kim'),
            ('Amanda', 'Martinez'), ('Christopher', 'Brown'), ('Laura', 'Davis'),
            ('James', 'Wilson'), ('Maria', 'Garcia'), ('Daniel', 'Lee'),
            ('Jennifer', 'Taylor'), ('Kevin', 'Anderson'), ('Nicole', 'Thomas'),
            ('Ryan', 'Moore'), ('Michelle', 'Jackson'), ('Andrew', 'White'),
            ('Stephanie', 'Harris'), ('Brandon', 'Martin'), ('Rachel', 'Thompson'),
            ('Justin', 'Garcia'), ('Melissa', 'Martinez'), ('Jason', 'Robinson'),
            ('Ashley', 'Clark'), ('Matthew', 'Rodriguez'), ('Brittany', 'Lewis'),
            ('Joshua', 'Walker'), ('Amber', 'Hall'), ('Tyler', 'Young'),
        ]
        
        clinic_addresses = [
            '123 Medical Plaza, Downtown',
            '456 Health Center Dr, Midtown',
            '789 Wellness Ave, Uptown',
            '321 Care Street, Eastside',
            '654 Hospital Road, Westside',
            '987 Clinic Blvd, Northside',
            '147 Doctor Lane, Southside',
            '258 Practice Way, Central',
            '369 Healthcare Park, Riverside',
            '741 Medical District, Lakeside',
        ]
        
        qualifications = [
            'MD, Harvard Medical School; Board Certified',
            'DO, Johns Hopkins University; 15 years experience',
            'MD, Stanford University; Fellowship in specialty',
            'MD, Yale School of Medicine; Chief Resident',
            'MD, University of Pennsylvania; Award-winning physician',
        ]
        
        for i, (first_name, last_name) in enumerate(provider_names):
            username = f'dr{last_name.lower()}{i}'
            
            if User.objects.filter(username=username).exists():
                self.stdout.write(f'Provider {username} already exists, skipping...')
                continue
            
            user = User.objects.create_user(
                username=username,
                email=f'{username}@healthcare.com',
                password='password123',
                first_name=first_name,
                last_name=last_name,
                role=User.PROVIDER
            )
            
            specialty = random.choice(specialties)
            
            bio = f"Dr. {first_name} {last_name} is a dedicated {specialty.name} specialist with extensive experience in patient care. Committed to providing compassionate and evidence-based medical treatment."
            
            profile = ProviderProfile.objects.create(
                user=user,
                specialty=specialty,
                bio=bio,
                qualifications=random.choice(qualifications),
                clinic_address=random.choice(clinic_addresses),
                rating=round(random.uniform(3.5, 5.0), 2)
            )
            
            days_available = random.sample(range(5), k=random.randint(3, 5))
            
            for day in days_available:
                if random.random() > 0.5:
                    Availability.objects.create(
                        provider=user,
                        day_of_week=day,
                        start_time=time(9, 0),
                        end_time=time(12, 0),
                        is_blocked=False
                    )
                
                if random.random() > 0.3:
                    Availability.objects.create(
                        provider=user,
                        day_of_week=day,
                        start_time=time(14, 0),
                        end_time=time(17, 0),
                        is_blocked=False
                    )
            
            self.stdout.write(self.style.SUCCESS(f'Created provider: Dr. {first_name} {last_name} ({specialty.name})'))
        
        self.stdout.write('Creating sample patient users...')
        patient_names = [
            ('John', 'Smith'), ('Emma', 'Jones'), ('Alex', 'Brown'),
            ('Sophia', 'Miller'), ('William', 'Davis')
        ]
        
        for first_name, last_name in patient_names:
            username = f'{first_name.lower()}{last_name.lower()}'
            
            if User.objects.filter(username=username).exists():
                self.stdout.write(f'Patient {username} already exists, skipping...')
                continue
            
            user = User.objects.create_user(
                username=username,
                email=f'{username}@example.com',
                password='password123',
                first_name=first_name,
                last_name=last_name,
                role=User.PATIENT
            )
            
            PatientProfile.objects.create(
                user=user,
                phone_number=f'+1-555-{random.randint(1000, 9999)}',
                address=f'{random.randint(100, 999)} Main Street, City'
            )
            
            self.stdout.write(self.style.SUCCESS(f'Created patient: {first_name} {last_name}'))
        
        # AI chat history removed - feature no longer used
            'What are the clinic hours for general practice?',
            'How do I reschedule my appointment?'
        ]

        for i, prompt in enumerate(sample_prompts):
            user = patients[i % len(patients)] if patients else None
            AIChatHistory.objects.create(
                user=user,
                session_id=uuid.uuid4(),
                prompt=prompt,
                response='This is a sample response generated for demo purposes.',
                context_data={'source': 'populate_data'}
            )

        # Also add an anonymous chat session sample
        AIChatHistory.objects.create(
            user=None,
            session_id=uuid.uuid4(),
            prompt='what can i ask you',
            response='You can ask about finding specialists, matching providers, and booking appointments.',
            context_data={'source': 'populate_data', 'anonymous': True}
        )
        
        admin_username = 'admin'
        if not User.objects.filter(username=admin_username).exists():
            admin_user = User.objects.create_superuser(
                username=admin_username,
                email='admin@healthcare.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(self.style.SUCCESS('Created admin user (username: admin, password: admin123)'))
        
        self.stdout.write(self.style.SUCCESS('\nData population completed successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Total Specialties: {Specialty.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Total Providers: {User.objects.filter(role=User.PROVIDER).count()}'))
        self.stdout.write(self.style.SUCCESS(f'Total Patients: {User.objects.filter(role=User.PATIENT).count()}'))
        self.stdout.write(self.style.WARNING('\nTest Credentials:'))
        self.stdout.write('Admin: username=admin, password=admin123')
        self.stdout.write('Patient: username=johnsmith, password=password123')
        self.stdout.write('Provider: username=drjohnson0, password=password123')
