# Sistem Mimarisi ve Tasarım — Başvurum

> Sorumlu: Arda

## Sistem Mimarisi
```mermaid
graph LR
    Client[Tarayıcı - React + MUI] --> API[FastAPI Backend]
    API --> DB[(PostgreSQL)]
    API --> LLM[LLM API]
```

## Veritabanı Şeması (ERD)
```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : sahip
    USERS ||--o{ USER_SKILLS : sahip
    APPLICATIONS ||--o{ STATUS_HISTORY : kayit
    APPLICATIONS ||--o| JOB_ANALYSES : analiz
```

## API Özeti
- `GET /health` - Sistem durumu kontrolü
- (Diğer uç noktaları ekleyin: `/auth/*`, `/applications`, `/applications/{id}/status`, `/skills`, `/analyses`)

## Mimari Kararlar (ADR)
### ADR-01: Karar Başlığı
- **Bağlam:** ...
- **Karar:** ...
- **Gerekçe:** ...

### ADR-02: LLM Sağlayıcı Seçimi (Hüseyin)
- **Bağlam:** ...
- **Karar:** ...
- **Gerekçe:** ...
