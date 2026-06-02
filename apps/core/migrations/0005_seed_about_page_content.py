from django.db import migrations


def seed_about_page(apps, schema_editor):
    AboutPageSettings = apps.get_model('core', 'AboutPageSettings')
    LeadershipMember = apps.get_model('core', 'LeadershipMember')

    if not AboutPageSettings.objects.exists():
        AboutPageSettings.objects.create(
            partners_title='Партнёры',
            partners_text='Администрации района, школы и колледжи, молодёжные общественные объединения, городские культурные площадки.',
            is_active=True,
        )

    if not LeadershipMember.objects.exists():
        LeadershipMember.objects.bulk_create(
            [
                LeadershipMember(
                    full_name='Петрова Анна Сергеевна',
                    position='Директор ПМДЦ «Фрунзенский»',
                    phone='+7 (812) 123-45-67',
                    email='director@centerfrunze.ru',
                    order=10,
                    is_active=True,
                ),
                LeadershipMember(
                    full_name='Романов Илья Дмитриевич',
                    position='Заместитель директора по работе с молодёжью',
                    phone='+7 (812) 123-45-68',
                    email='romanoff.id@centerfrunze.ru',
                    order=20,
                    is_active=True,
                ),
                LeadershipMember(
                    full_name='Лебедева Мария Викторовна',
                    position='Заместитель директора по развитию клубов и студий',
                    phone='+7 (812) 123-45-69',
                    email='lebedeva.mv@centerfrunze.ru',
                    order=30,
                    is_active=True,
                ),
            ]
        )


def unseed_about_page(apps, schema_editor):
    AboutPageSettings = apps.get_model('core', 'AboutPageSettings')
    LeadershipMember = apps.get_model('core', 'LeadershipMember')
    LeadershipMember.objects.filter(
        email__in=[
            'director@centerfrunze.ru',
            'romanoff.id@centerfrunze.ru',
            'lebedeva.mv@centerfrunze.ru',
        ]
    ).delete()
    AboutPageSettings.objects.filter(partners_title='Партнёры').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0004_aboutpagesettings_leadershipmember_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_about_page, unseed_about_page),
    ]
