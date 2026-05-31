"""
OceanWatch — Mock Data Seeder (SQLite-compatible)
"""

import asyncio
import json
import random
import uuid
from datetime import datetime, timedelta, timezone

from app.database.session import async_session_factory, init_db
from app.models.alert import Alert
from app.models.precaution import Precaution
from app.models.report import Report, ReportMedia
from app.models.response import Response
from app.models.user import User
from app.utils.security import hash_password

LOCATIONS = [
    {"name": "Marina Beach, Chennai", "lat": 13.0500, "lon": 80.2824},
    {"name": "Juhu Beach, Mumbai", "lat": 19.0988, "lon": 72.8267},
    {"name": "Puri Beach, Odisha", "lat": 19.7983, "lon": 85.8249},
    {"name": "Kovalam Beach, Kerala", "lat": 8.3988, "lon": 76.9781},
    {"name": "Goa Calangute Beach", "lat": 15.5440, "lon": 73.7551},
    {"name": "Digha Beach, West Bengal", "lat": 21.6275, "lon": 87.5097},
    {"name": "Visakhapatnam Coast", "lat": 17.7231, "lon": 83.3013},
    {"name": "Kanyakumari Cape", "lat": 8.0883, "lon": 77.5385},
    {"name": "Mangalore Coast", "lat": 12.9141, "lon": 74.8560},
    {"name": "Paradip Port, Odisha", "lat": 20.3164, "lon": 86.6115},
    {"name": "Karwar Beach, Karnataka", "lat": 14.8127, "lon": 74.1240},
    {"name": "Diu Beach, Gujarat", "lat": 20.7141, "lon": 70.9875},
    {"name": "Mahabalipuram Shore", "lat": 12.6269, "lon": 80.1927},
    {"name": "Mandvi Beach, Kutch", "lat": 22.8338, "lon": 69.3498},
    {"name": "Chilika Lake Coast", "lat": 19.7257, "lon": 85.3208},
]

HAZARD_TYPES = ["high_tide", "storm", "oil_spill", "dead_marine_life", "coastal_flooding",
                "tsunami_indicator", "illegal_waste_dumping", "cyclone", "dangerous_waves",
                "coastal_erosion", "marine_pollution"]

REPORT_TEMPLATES = [
    {"type": "high_tide", "title": "Unusually high tide at {loc}", "desc": "Water levels significantly above normal. Waves reaching beyond the usual tideline. Locals report water entering low-lying areas."},
    {"type": "storm", "title": "Severe storm approaching {loc}", "desc": "Dark clouds gathering rapidly. Wind speeds estimated 60-80 km/h. Fishermen returning early."},
    {"type": "oil_spill", "title": "Oil slick spotted near {loc}", "desc": "Dark oil sheen visible on water surface spanning ~200 meters. Dead fish washing ashore."},
    {"type": "dead_marine_life", "title": "Mass fish die-off at {loc}", "desc": "Hundreds of dead fish along 500m stretch. Species include sardines and mackerel. Water appears discolored."},
    {"type": "coastal_flooding", "title": "Coastal flooding in {loc}", "desc": "Seawater inundating coastal roads. ~2 feet standing water in low-lying areas. Residents evacuating."},
    {"type": "tsunami_indicator", "title": "Unusual wave withdrawal at {loc}", "desc": "Significant water recession observed. Sea receded ~50 meters beyond normal low tide."},
    {"type": "illegal_waste_dumping", "title": "Industrial waste dumping near {loc}", "desc": "Pipe discharge releasing greenish effluent into the sea. Strong chemical odor."},
    {"type": "cyclone", "title": "Cyclonic activity near {loc}", "desc": "Barometric pressure dropping rapidly. IMD tracking low-pressure system."},
    {"type": "dangerous_waves", "title": "Dangerous waves at {loc}", "desc": "Wave heights exceeding 4 meters. Several boats capsized. Coast Guard rescue underway."},
    {"type": "coastal_erosion", "title": "Severe erosion at {loc}", "desc": "Significant land loss. Beach retreated ~3 meters in past week. Structures at risk."},
    {"type": "marine_pollution", "title": "Plastic waste at {loc}", "desc": "Large quantities of plastic debris washing ashore. ~500kg waste along 1km stretch."},
]


async def seed_database():
    await init_db()

    async with async_session_factory() as db:
        print("🌊 Seeding OceanWatch database...\n")

        # ── Users ──────────────────
        print("  Creating users...")
        users = []

        admin = User(username="admin", email="admin@oceanwatch.io",
                     password_hash=hash_password("Admin@123"), role="admin",
                     full_name="System Administrator", verification_status="verified",
                     is_active=True, reputation_score=100,
                     security_question="What is the name of the platform?",
                     security_answer_hash=hash_password("oceanwatch"))
        db.add(admin)
        users.append(admin)

        authority_data = [
            ("cmdr_sharma", "sharma@coastguard.gov", "Cmdr. Vikram Sharma", "Indian Coast Guard"),
            ("dir_patel", "patel@ndma.gov.in", "Dr. Priya Patel", "NDMA Director"),
            ("capt_reddy", "reddy@navy.mil", "Capt. Arjun Reddy", "Indian Navy"),
            ("collector_das", "das@gov.in", "Shri Rajesh Das", "District Collector"),
        ]
        authorities = []
        for uname, email, name, badge in authority_data:
            u = User(username=uname, email=email, password_hash=hash_password("Authority@123"),
                     role="authority", full_name=name, authority_badge=badge,
                     verification_status="verified", is_active=True, reputation_score=95,
                     security_question="What is your designation?",
                     security_answer_hash=hash_password(badge.lower()))
            db.add(u)
            authorities.append(u)
            users.append(u)

        team_data = [
            ("team_alpha", "alpha@coastguard.gov", "Response Team Alpha"),
            ("team_bravo", "bravo@ndma.gov.in", "Response Team Bravo"),
            ("team_charlie", "charlie@navy.mil", "Response Team Charlie"),
        ]
        teams = []
        for uname, email, name in team_data:
            u = User(username=uname, email=email, password_hash=hash_password("Team@123"),
                     role="response_team", full_name=name, verification_status="verified",
                     is_active=True, reputation_score=90)
            db.add(u)
            teams.append(u)
            users.append(u)

        citizen_data = [
            ("fisherman_raju", "raju@gmail.com", "Raju Fisherman"),
            ("coastal_meera", "meera@gmail.com", "Meera Kumari"),
            ("surfer_arun", "arun@gmail.com", "Arun Nair"),
            ("marina_watch", "marina.watch@gmail.com", "Marina Watch Volunteer"),
            ("beach_guard", "beachguard@gmail.com", "Suresh Kumar"),
            ("ocean_eye", "oceaneye@gmail.com", "Divya Menon"),
        ]
        citizens = []
        for uname, email, name in citizen_data:
            u = User(username=uname, email=email, password_hash=hash_password("Citizen@123"),
                     role="citizen", full_name=name, verification_status="verified",
                     is_active=True, reputation_score=random.uniform(40, 85),
                     security_question="What is your favorite beach?",
                     security_answer_hash=hash_password("marina"))
            db.add(u)
            citizens.append(u)
            users.append(u)

        await db.flush()
        print(f"  ✓ {len(users)} users created")

        # ── Reports ──────────────────
        print("  Creating reports...")
        severities = ["low", "moderate", "high", "critical", "catastrophic"]
        val_choices = ["pending", "pending", "verified", "verified", "verified", "disputed"]
        reports = []

        for i in range(25):
            loc = random.choice(LOCATIONS)
            tpl = random.choice(REPORT_TEMPLATES)
            citizen = random.choice(citizens)
            severity = random.choice(severities)
            days_ago = random.randint(0, 30)
            created = datetime.now(timezone.utc) - timedelta(days=days_ago, hours=random.randint(0, 23))
            val_status = random.choice(val_choices)
            rep_status = "submitted"
            validated_by = None
            validated_at = None

            if val_status == "verified":
                rep_status = random.choice(["validated", "forwarded", "resolved"])
                validated_by = random.choice(authorities).id
                validated_at = created + timedelta(hours=random.randint(1, 12))

            report = Report(
                user_id=citizen.id, title=tpl["title"].format(loc=loc["name"]),
                description=tpl["desc"], hazard_type=tpl["type"], severity_level=severity,
                latitude=loc["lat"] + random.uniform(-0.01, 0.01),
                longitude=loc["lon"] + random.uniform(-0.01, 0.01),
                location_name=loc["name"], status=rep_status, validation_status=val_status,
                validated_by=validated_by, validated_at=validated_at,
                repost_count=random.randint(0, 50), view_count=random.randint(10, 500),
                fake_report_flag=False, created_at=created, updated_at=created,
            )
            db.add(report)
            reports.append(report)

        await db.flush()
        print(f"  ✓ {len(reports)} reports created")

        # ── Media ──────────────────
        print("  Adding media...")
        mc = 0
        for report in reports:
            for j in range(random.randint(1, 3)):
                m = ReportMedia(report_id=report.id,
                               media_url=f"/media/reports/mock_{report.id[:8]}_{j}.jpg",
                               media_type="image", thumbnail_url=f"/media/reports/thumb_{report.id[:8]}_{j}.jpg",
                               file_size_bytes=random.randint(100000, 5000000),
                               mime_type="image/jpeg", width=1920, height=1080)
                db.add(m)
                mc += 1
        print(f"  ✓ {mc} media files")

        # ── Alerts ──────────────────
        print("  Creating alerts...")
        alert_data = [
            ("Cyclone Warning: Bay of Bengal", "emergency", "Tamil Nadu, Andhra Pradesh Coast"),
            ("High Tide Advisory: West Coast", "watch", "Mumbai, Goa Coastal Belt"),
            ("Oil Spill Alert: Chennai Port", "warning", "North Chennai Coast"),
            ("Tsunami Watch: Indian Ocean", "catastrophic", "Entire Eastern Coastline"),
            ("Storm Surge Advisory: Odisha", "advisory", "Paradip, Puri Coast"),
        ]
        for title, level, region in alert_data:
            a = Alert(issued_by=random.choice(authorities).id, title=title,
                      description=f"Official alert issued for {region}. Monitor closely.",
                      instructions="Stay indoors. Avoid coastal areas.",
                      danger_level=level, target_region=region, alert_status="active",
                      is_pinned=level in ("emergency", "catastrophic"),
                      expires_at=datetime.now(timezone.utc) + timedelta(days=random.randint(1, 7)))
            db.add(a)
        print(f"  ✓ {len(alert_data)} alerts")

        # ── Responses ──────────────────
        print("  Creating responses...")
        rc = 0
        forwarded = [r for r in reports if r.status in ("forwarded", "resolved")]
        for report in forwarded[:8]:
            resp = Response(report_id=report.id, response_team_id=random.choice(teams).id,
                           assigned_by=random.choice(authorities).id,
                           response_status=random.choice(["assigned", "en_route", "active", "resolved"]),
                           notes=f"Team dispatched to {report.location_name}",
                           priority_level=random.choice(["low", "normal", "high", "urgent"]))
            db.add(resp)
            rc += 1
        print(f"  ✓ {rc} responses")

        # ── Precautions ──────────────────
        print("  Creating precautions...")
        prec_data = [
            ("high_tide", "High Tide Safety", "Stay away from waterline. Move to higher ground.",
             ["Monitor warnings", "Keep emergency kit"], ["Don't walk near shore", "Don't ignore sirens"]),
            ("cyclone", "Cyclone Preparedness", "Board up windows. Stock supplies for 72 hours.",
             ["Store documents in waterproof bags", "Keep battery radio"], ["Don't go outside", "Don't use elevators"]),
            ("tsunami_indicator", "Tsunami Response", "Move inland immediately if earthquake felt near coast.",
             ["Move to high ground", "Listen to broadcasts"], ["Don't go to beach to watch", "Don't return until all-clear"]),
            ("oil_spill", "Oil Spill Safety", "Avoid contact with oily water. Wear protective gear.",
             ["Report to coast guard", "Document with photos"], ["Don't swim in affected water", "Don't burn oil"]),
            ("storm", "Storm Safety", "Seek sturdy shelter. Stay away from windows.",
             ["Secure loose items", "Have flashlights ready"], ["Don't venture out during peak", "Don't shelter under trees"]),
        ]
        for htype, title, guidelines, dos, donts in prec_data:
            p = Precaution(hazard_type=htype, title=title, description=f"Guidelines for {title.lower()}.",
                          safety_guidelines=guidelines, evacuation_advice="Follow official evacuation orders.",
                          dos=json.dumps(dos), donts=json.dumps(donts),
                          emergency_contacts=json.dumps({"coast_guard": "1554", "disaster_mgmt": "1078"}),
                          multilingual_content=json.dumps({"hi": {"title": f"{title} (हिंदी)"}}))
            db.add(p)
        print(f"  ✓ {len(prec_data)} precautions")

        await db.commit()
        print(f"\n🌊 Database seeded successfully!")
        print(f"   Login credentials:")
        print(f"   Admin:     admin@oceanwatch.io / Admin@123")
        print(f"   Authority: sharma@coastguard.gov / Authority@123")
        print(f"   Team:      alpha@coastguard.gov / Team@123")
        print(f"   Citizen:   raju@gmail.com / Citizen@123")


if __name__ == "__main__":
    asyncio.run(seed_database())
