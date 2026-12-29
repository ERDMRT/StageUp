"""Şemadaki kuralların veritabanı tarafından da korunduğunu doğrular.

ORM'i atlayan ham SQL kullanılan yerler bilinçlidir: uygulama koduna güvenmeden, kısıtın tabloda
gerçekten var olduğu test edilir.
"""

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.models import (
    Application,
    ApplicationStatus,
    JobAnalysis,
    SkillLevel,
    StatusHistory,
    User,
    UserSkill,
)
from src.backend.repositories import users


def make_user(session: Session, email: str = "ali@ornek.com") -> User:
    return users.create(session, email=email, password_hash="hash")


def make_application(session: Session, user: User, **overrides: object) -> Application:
    values = {"company": "Örnek A.Ş.", "position": "Backend Stajyeri", "applied_at": date(2026, 12, 1)}
    application = Application(user_id=user.id, **(values | overrides))
    session.add(application)
    session.flush()
    return application


def make_analysis(session: Session, user: User, **overrides: object) -> JobAnalysis:
    values = {
        "job_text": "Python bilen stajyer arıyoruz.",
        "required_skills": ["Python"],
        "preferred_skills": [],
        "llm_model": "test-modeli",
    }
    analysis = JobAnalysis(user_id=user.id, **(values | overrides))
    session.add(analysis)
    session.flush()
    return analysis


def count(session: Session, model: type) -> int:
    return session.scalar(select(func.count()).select_from(model))


# --- applications ---


def test_basvuru_varsayilan_olarak_applied_durumunda_baslar(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session))
    db_session.commit()
    db_session.refresh(application)

    assert application.status is ApplicationStatus.APPLIED
    assert application.created_at is not None
    assert application.updated_at is not None
    assert (application.job_url, application.notes, application.interview_at) == (None, None, None)


def test_durum_veritabaninda_deger_olarak_saklanir(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session), status=ApplicationStatus.INTERVIEW)
    db_session.commit()

    stored = db_session.execute(text("SELECT status FROM applications")).scalar_one()
    assert stored == "interview"
    db_session.refresh(application)
    assert application.status is ApplicationStatus.INTERVIEW


def test_ham_sql_ile_eklenen_basvuru_da_applied_baslar(db_session: Session) -> None:
    user = make_user(db_session)

    db_session.execute(
        text(
            "INSERT INTO applications (user_id, company, position, applied_at) "
            "VALUES (:user_id, 'Örnek', 'Stajyer', '2026-12-01')"
        ),
        {"user_id": user.id},
    )

    assert db_session.scalars(select(Application.status)).one() is ApplicationStatus.APPLIED


def test_gecersiz_durum_veritabani_kisitina_takilir(db_session: Session) -> None:
    user = make_user(db_session)

    with pytest.raises(IntegrityError):
        db_session.execute(
            text(
                "INSERT INTO applications (user_id, company, position, applied_at, status) "
                "VALUES (:user_id, 'Örnek', 'Stajyer', '2026-12-01', 'beklemede')"
            ),
            {"user_id": user.id},
        )


def test_orm_gecersiz_durum_degerini_veritabanina_gondermez(db_session: Session) -> None:
    user = make_user(db_session)
    db_session.add(
        Application(user_id=user.id, company="Ö", position="S", applied_at=date(2026, 12, 1), status="x")
    )

    with pytest.raises(Exception, match="'x' is not among the defined enum values"):
        db_session.flush()


@pytest.mark.parametrize("missing", ["company", "position", "applied_at"])
def test_basvurunun_zorunlu_alanlari_bos_birakilamaz(db_session: Session, missing: str) -> None:
    user = make_user(db_session)

    with pytest.raises(IntegrityError):
        make_application(db_session, user, **{missing: None})


def test_olmayan_kullaniciya_basvuru_eklenemez(db_session: Session) -> None:
    db_session.add(Application(user_id=999, company="Ö", position="S", applied_at=date(2026, 12, 1)))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_mulakat_tarihi_saklanir(db_session: Session) -> None:
    interview_at = datetime(2027, 1, 15, 14, 30, tzinfo=UTC)
    application = make_application(db_session, make_user(db_session), interview_at=interview_at)
    db_session.commit()
    db_session.refresh(application)

    # SQLite saat dilimini saklamaz; karşılaştırma saat dilimi atılarak yapılır.
    assert application.interview_at.replace(tzinfo=None) == interview_at.replace(tzinfo=None)


# --- status_history ---


def test_durum_gecmisi_ilk_kayitta_onceki_durum_bos_olabilir(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session))
    db_session.add(StatusHistory(application_id=application.id, to_status=ApplicationStatus.APPLIED))
    db_session.commit()

    entry = db_session.scalars(select(StatusHistory)).one()
    assert (entry.from_status, entry.to_status) == (None, ApplicationStatus.APPLIED)
    assert entry.changed_at is not None


def test_durum_gecmisi_zaman_sirasiyla_gelir(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session))
    start = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
    steps = [
        (None, ApplicationStatus.APPLIED, start),
        (ApplicationStatus.INTERVIEW, ApplicationStatus.OFFER, start + timedelta(days=9)),
        (ApplicationStatus.APPLIED, ApplicationStatus.INTERVIEW, start + timedelta(days=3)),
    ]
    for from_status, to_status, changed_at in steps:
        db_session.add(
            StatusHistory(
                application_id=application.id,
                from_status=from_status,
                to_status=to_status,
                changed_at=changed_at,
            )
        )
    db_session.commit()
    db_session.refresh(application)

    assert [entry.to_status for entry in application.history] == [
        ApplicationStatus.APPLIED,
        ApplicationStatus.INTERVIEW,
        ApplicationStatus.OFFER,
    ]


@pytest.mark.parametrize("column", ["from_status", "to_status"])
def test_durum_gecmisinde_gecersiz_durum_kisita_takilir(db_session: Session, column: str) -> None:
    application = make_application(db_session, make_user(db_session))
    values = {"from_status": "applied", "to_status": "interview"} | {column: "beklemede"}

    with pytest.raises(IntegrityError):
        db_session.execute(
            text(
                "INSERT INTO status_history (application_id, from_status, to_status) "
                "VALUES (:application_id, :from_status, :to_status)"
            ),
            {"application_id": application.id, **values},
        )


def test_basvuru_silinince_durum_gecmisi_de_silinir(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session))
    db_session.add(StatusHistory(application_id=application.id, to_status=ApplicationStatus.APPLIED))
    db_session.commit()

    # ORM'in cascade'i değil, veritabanındaki ON DELETE CASCADE sınanıyor.
    db_session.execute(delete(Application).where(Application.id == application.id))
    db_session.commit()

    assert count(db_session, StatusHistory) == 0


def test_orm_ile_silinen_basvurunun_gecmisi_de_silinir(db_session: Session) -> None:
    application = make_application(db_session, make_user(db_session))
    db_session.add(StatusHistory(application_id=application.id, to_status=ApplicationStatus.APPLIED))
    db_session.commit()

    db_session.delete(application)
    db_session.commit()

    assert (count(db_session, Application), count(db_session, StatusHistory)) == (0, 0)


# --- job_analyses ---


def test_analiz_yetenek_listelerini_json_olarak_saklar(db_session: Session) -> None:
    analysis = make_analysis(
        db_session,
        make_user(db_session),
        position="Backend Geliştirici Stajyeri",
        experience="En az 3 ay proje deneyimi",
        required_skills=["Python", "SQL"],
        preferred_skills=["FastAPI", "İletişim becerisi"],
    )
    db_session.commit()
    db_session.expire_all()

    loaded = db_session.get(JobAnalysis, analysis.id)
    assert loaded.required_skills == ["Python", "SQL"]
    assert loaded.preferred_skills == ["FastAPI", "İletişim becerisi"]
    assert loaded.position == "Backend Geliştirici Stajyeri"
    assert loaded.experience == "En az 3 ay proje deneyimi"


def test_analiz_basvurusuz_ve_skorsuz_olusturulabilir(db_session: Session) -> None:
    analysis = make_analysis(db_session, make_user(db_session))
    db_session.commit()
    db_session.refresh(analysis)

    assert analysis.application_id is None
    assert (analysis.match_score, analysis.matched_skills, analysis.missing_skills) == (None, None, None)
    assert (analysis.position, analysis.experience) == (None, None)


def test_analiz_uyum_sonucunu_saklar(db_session: Session) -> None:
    analysis = make_analysis(
        db_session,
        make_user(db_session),
        match_score=67,
        matched_skills=["Python", "SQL"],
        missing_skills=["Docker"],
    )
    db_session.commit()
    db_session.expire_all()

    loaded = db_session.get(JobAnalysis, analysis.id)
    assert loaded.match_score == 67
    assert (loaded.matched_skills, loaded.missing_skills) == (["Python", "SQL"], ["Docker"])


@pytest.mark.parametrize("score", [0, 100])
def test_uyum_skoru_sinir_degerleri_kabul_edilir(db_session: Session, score: int) -> None:
    assert make_analysis(db_session, make_user(db_session), match_score=score).match_score == score


@pytest.mark.parametrize("score", [-1, 101])
def test_uyum_skoru_0_100_disinda_olamaz(db_session: Session, score: int) -> None:
    user = make_user(db_session)

    with pytest.raises(IntegrityError):
        make_analysis(db_session, user, match_score=score)


def test_bir_basvurunun_en_fazla_bir_analizi_olur(db_session: Session) -> None:
    user = make_user(db_session)
    application = make_application(db_session, user)
    make_analysis(db_session, user, application_id=application.id)
    db_session.commit()

    with pytest.raises(IntegrityError):
        make_analysis(db_session, user, application_id=application.id)


def test_basvuruya_bagli_olmayan_birden_fazla_analiz_olabilir(db_session: Session) -> None:
    user = make_user(db_session)

    make_analysis(db_session, user)
    make_analysis(db_session, user)

    assert count(db_session, JobAnalysis) == 2


def test_basvuru_silinince_analiz_kalir_baglantisi_bosalir(db_session: Session) -> None:
    user = make_user(db_session)
    application = make_application(db_session, user)
    analysis = make_analysis(db_session, user, application_id=application.id)
    db_session.commit()

    db_session.execute(delete(Application).where(Application.id == application.id))
    db_session.commit()
    db_session.refresh(analysis)

    assert count(db_session, JobAnalysis) == 1
    assert analysis.application_id is None


# --- user_skills ---


def test_yetenek_seviyeli_ve_seviyesiz_eklenebilir(db_session: Session) -> None:
    user = make_user(db_session)
    db_session.add_all(
        [
            UserSkill(user_id=user.id, name="Python", normalized_name="python", level=SkillLevel.ADVANCED),
            UserSkill(user_id=user.id, name="Docker", normalized_name="docker"),
        ]
    )
    db_session.commit()

    levels = dict(db_session.execute(select(UserSkill.normalized_name, UserSkill.level)).all())
    assert levels == {"python": SkillLevel.ADVANCED, "docker": None}
    stored = db_session.execute(text("SELECT level FROM user_skills WHERE name = 'Python'")).scalar_one()
    assert stored == "advanced"


def test_ayni_yetenek_ayni_kullaniciya_ikinci_kez_eklenemez(db_session: Session) -> None:
    user = make_user(db_session)
    db_session.add(UserSkill(user_id=user.id, name="Python", normalized_name="python"))
    db_session.commit()

    db_session.add(UserSkill(user_id=user.id, name="  PYTHON ", normalized_name="python"))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_ayni_yetenek_farkli_kullanicilara_eklenebilir(db_session: Session) -> None:
    first, second = make_user(db_session, "ali@ornek.com"), make_user(db_session, "veli@ornek.com")

    db_session.add_all(
        [
            UserSkill(user_id=first.id, name="Python", normalized_name="python"),
            UserSkill(user_id=second.id, name="Python", normalized_name="python"),
        ]
    )
    db_session.flush()

    assert count(db_session, UserSkill) == 2


def test_gecersiz_yetenek_seviyesi_kisita_takilir(db_session: Session) -> None:
    user = make_user(db_session)

    with pytest.raises(IntegrityError):
        db_session.execute(
            text(
                "INSERT INTO user_skills (user_id, name, normalized_name, level) "
                "VALUES (:user_id, 'Python', 'python', 'usta')"
            ),
            {"user_id": user.id},
        )


# --- users ---


def test_kullanici_silinince_tum_kayitlari_silinir(db_session: Session) -> None:
    user, other = make_user(db_session, "ali@ornek.com"), make_user(db_session, "veli@ornek.com")
    application = make_application(db_session, user)
    db_session.add(StatusHistory(application_id=application.id, to_status=ApplicationStatus.APPLIED))
    db_session.add(UserSkill(user_id=user.id, name="Python", normalized_name="python"))
    make_analysis(db_session, user, application_id=application.id)
    make_application(db_session, other)
    db_session.commit()

    db_session.execute(delete(User).where(User.id == user.id))
    db_session.commit()

    assert count(db_session, User) == 1
    # Diğer kullanıcının başvurusu yerinde durur.
    assert db_session.scalars(select(Application.user_id)).all() == [other.id]
    for model in (StatusHistory, UserSkill, JobAnalysis):
        assert count(db_session, model) == 0


def test_model_repr_kisisel_veri_icermez(db_session: Session) -> None:
    user = users.create(db_session, email="ali@ornek.com", password_hash="gizli-hash", full_name="Ali Veli")

    assert repr(user) == f"<User id={user.id}>"
