import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.models import User
from src.backend.repositories import users


def test_create_kullaniciyi_ekler_ve_kimlik_atar(db_session: Session) -> None:
    user = users.create(db_session, email="ali@ornek.com", password_hash="hash", full_name="Ali Veli")

    assert user.id is not None
    assert (user.email, user.password_hash, user.full_name) == ("ali@ornek.com", "hash", "Ali Veli")
    assert user.created_at is not None


def test_create_ad_soyad_olmadan_da_calisir(db_session: Session) -> None:
    assert users.create(db_session, email="ali@ornek.com", password_hash="hash").full_name is None


def test_create_e_postayi_kucuk_harfe_cevirip_bosluklari_atar(db_session: Session) -> None:
    user = users.create(db_session, email="  Ali.Veli@Ornek.COM ", password_hash="hash")

    assert user.email == "ali.veli@ornek.com"


@pytest.mark.parametrize("second_email", ["ali@ornek.com", "ALI@ornek.com", " ali@ornek.com "])
def test_create_ayni_e_posta_ikinci_kez_eklenemez(db_session: Session, second_email: str) -> None:
    users.create(db_session, email="ali@ornek.com", password_hash="hash")
    db_session.commit()

    with pytest.raises(IntegrityError):
        users.create(db_session, email=second_email, password_hash="baska-hash")

    db_session.rollback()
    assert db_session.scalar(select(func.count()).select_from(User)) == 1


def test_create_commit_etmez_islemi_cagiran_bitirir(db_session: Session) -> None:
    users.create(db_session, email="ali@ornek.com", password_hash="hash")

    db_session.rollback()

    assert users.get_by_email(db_session, "ali@ornek.com") is None


def test_get_by_id_kullaniciyi_bulur(db_session: Session) -> None:
    created = users.create(db_session, email="ali@ornek.com", password_hash="hash")

    assert users.get_by_id(db_session, created.id) is created


def test_get_by_id_olmayan_kullanici_icin_none_doner(db_session: Session) -> None:
    assert users.get_by_id(db_session, 999) is None


@pytest.mark.parametrize("lookup", ["ali@ornek.com", "ALI@ORNEK.COM", "  Ali@Ornek.com  "])
def test_get_by_email_harf_ve_bosluk_farkini_yok_sayar(db_session: Session, lookup: str) -> None:
    created = users.create(db_session, email="ali@ornek.com", password_hash="hash")

    assert users.get_by_email(db_session, lookup) is created


def test_get_by_email_olmayan_kullanici_icin_none_doner(db_session: Session) -> None:
    users.create(db_session, email="ali@ornek.com", password_hash="hash")

    assert users.get_by_email(db_session, "veli@ornek.com") is None
