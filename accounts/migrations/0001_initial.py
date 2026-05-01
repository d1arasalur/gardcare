from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('previous_background', models.CharField(choices=[('IT', 'Information Technology'), ('ENGINEERING', 'Engineering'), ('FINANCE', 'Finance'), ('HEALTHCARE', 'Healthcare'), ('EDUCATION', 'Education'), ('OTHER', 'Other')], default='IT', max_length=20)),
                ('experience_level', models.CharField(choices=[('BEGINNER', 'Complete Beginner'), ('SOME', 'Some Experience (< 1 year)'), ('INTERMEDIATE', 'Intermediate (1-3 years)'), ('EXPERIENCED', 'Experienced (3+ years)')], default='BEGINNER', max_length=20)),
                ('primary_interest', models.CharField(choices=[('GARDENING', 'Home Gardening'), ('FARMING', 'Commercial Farming'), ('ORGANIC', 'Organic Farming'), ('HYDROPONICS', 'Hydroponics'), ('PERMACULTURE', 'Permaculture'), ('MIXED', 'Mixed / Not Sure Yet')], default='GARDENING', max_length=20)),
                ('location', models.CharField(blank=True, max_length=200)),
                ('bio', models.TextField(blank=True)),
                ('profile_picture', models.ImageField(blank=True, null=True, upload_to='profiles/')),
                ('phone', models.CharField(blank=True, max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to='auth.user')),
            ],
        ),
    ]
