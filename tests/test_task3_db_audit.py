"""Task 3 tests: all 18 entities, corpus seeding, and PII-masked audit logging."""

from sqlalchemy import inspect
from sqlalchemy.orm import sessionmaker

from backend.app.db.models import Base, BusinessProfile
from backend.app.db.seed import init_db_and_seed
from backend.app.db.session import create_db_engine
from backend.app.services.audit import log_audit_event


def test_18_tables_created_and_seeded(tmp_path) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 't3.db'}")
    Session = sessionmaker(bind=eng, expire_on_commit=False)
    with Session() as db:
        init_db_and_seed(eng, db)
        tables = inspect(eng).get_table_names()
        assert len(tables) == 19
        assert len(Base.metadata.tables) == 19
        assert "decision_packs" in tables
    eng.dispose()


def test_audit_logger_masks_pii(tmp_path) -> None:
    eng = create_db_engine(f"sqlite:///{tmp_path / 't3_audit.db'}")
    Session = sessionmaker(bind=eng, expire_on_commit=False)
    with Session() as db:
        init_db_and_seed(eng, db)
        prof = BusinessProfile(
            business_name="Test Snacks",
            operating_states=["MH"],
            primary_activity="packaged_snacks_manufacturing",
            preferred_lang="en",
        )
        db.add(prof)
        db.flush()

        evt = log_audit_event(
            db,
            profile_id=prof.profile_id,
            event_type="FACT_ADDED",
            actor="user",
            payload={
                "aadhaar": "1234 5678 9012",
                "pan": "ABCDE1234F",
                "phone": "9876543210",
                "email": "owner@snacks.in",
            },
        )
        db.commit()
        assert evt.payload_masked["aadhaar"] == "XXXX-XXXX-XXXX"
        assert evt.payload_masked["pan"] == "XXXXX0000X"
        assert evt.payload_masked["phone"] == "XXXXXX0000"
        assert evt.payload_masked["email"] == "***@***.***"
    eng.dispose()
