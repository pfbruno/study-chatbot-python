-- 0001: baseline compatível com a inicialização legada do FastAPI.
-- Origem: app/database.py, app/credit_limits.py, app/api.py e app/exams/models.py.
-- Não representa o modelo final; mantém campos e tabelas legados por compatibilidade.
-- Executar em transação sobre banco novo ou após auditoria de compatibilidade.
-- Não contém dados, credenciais nem operações destrutivas.

CREATE TABLE IF NOT EXISTS interactions (
    id BIGSERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    category TEXT NOT NULL,
    response TEXT NOT NULL,
    created_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    password_salt TEXT NOT NULL,
    plan TEXT NOT NULL DEFAULT 'free',
    subscription_status TEXT NOT NULL DEFAULT 'inactive',
    current_period_end TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
    );

ALTER TABLE users ADD COLUMN IF NOT EXISTS subscription_status TEXT NOT NULL DEFAULT 'inactive';

ALTER TABLE users ADD COLUMN IF NOT EXISTS current_period_end TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS stripe_customer_id TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS stripe_subscription_id TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS stripe_price_id TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS stripe_checkout_session_id TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS plan_updated_at TEXT;

ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS auth_tokens (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    revoked_at TEXT
    );

CREATE TABLE IF NOT EXISTS user_daily_usage (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    usage_date TEXT NOT NULL,
    simulations_generated INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id, usage_date)
    );

CREATE TABLE IF NOT EXISTS guest_daily_usage (
    id BIGSERIAL PRIMARY KEY,
    guest_key TEXT NOT NULL,
    usage_date TEXT NOT NULL,
    simulations_generated INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(guest_key, usage_date)
    );

CREATE TABLE IF NOT EXISTS stripe_webhook_events (
    id BIGSERIAL PRIMARY KEY,
    event_id TEXT NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    processed_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS simulations_v2 (
    id BIGSERIAL PRIMARY KEY,
    owner_user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    exam_type TEXT NOT NULL,
    year INTEGER NOT NULL,
    subject TEXT,
    question_count INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS simulation_ratings_v2 (
    id BIGSERIAL PRIMARY KEY,
    simulation_id BIGINT NOT NULL REFERENCES simulations_v2(id) ON DELETE CASCADE,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(simulation_id, user_id)
    );

CREATE TABLE IF NOT EXISTS simulation_attempts_v2 (
    id BIGSERIAL PRIMARY KEY,
    simulation_id BIGINT NOT NULL REFERENCES simulations_v2(id) ON DELETE CASCADE,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    submitted_at TEXT NOT NULL,
    average_time_seconds DOUBLE PRECISION NOT NULL,
    correct_count INTEGER NOT NULL,
    wrong_count INTEGER NOT NULL,
    accuracy_rate DOUBLE PRECISION NOT NULL,
    error_rate DOUBLE PRECISION NOT NULL
    );

CREATE TABLE IF NOT EXISTS simulation_attempt_answers_v2 (
    id BIGSERIAL PRIMARY KEY,
    attempt_id BIGINT NOT NULL REFERENCES simulation_attempts_v2(id) ON DELETE CASCADE,
    question_number INTEGER NOT NULL,
    selected_option TEXT,
    is_correct INTEGER NOT NULL,
    time_spent_seconds DOUBLE PRECISION NOT NULL
    );

CREATE TABLE IF NOT EXISTS hook_activity_events (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    subject TEXT,
    score_percentage DOUBLE PRECISION,
    time_spent_seconds DOUBLE PRECISION,
    metadata_json TEXT,
    created_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS hook_daily_goals (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    goal_date TEXT NOT NULL,
    target_questions INTEGER NOT NULL DEFAULT 10,
    target_simulations INTEGER NOT NULL DEFAULT 1,
    target_exams INTEGER NOT NULL DEFAULT 1,
    target_minutes INTEGER NOT NULL DEFAULT 30,
    progress_questions INTEGER NOT NULL DEFAULT 0,
    progress_simulations INTEGER NOT NULL DEFAULT 0,
    progress_exams INTEGER NOT NULL DEFAULT 0,
    progress_minutes INTEGER NOT NULL DEFAULT 0,
    progress_review_completed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id, goal_date)
    );

CREATE INDEX IF NOT EXISTS idx_interactions_created_at ON interactions(created_at);

CREATE INDEX IF NOT EXISTS idx_users_plan ON users(plan);

CREATE INDEX IF NOT EXISTS idx_users_subscription_status ON users(subscription_status);

CREATE INDEX IF NOT EXISTS idx_auth_tokens_user_id ON auth_tokens(user_id);

CREATE INDEX IF NOT EXISTS idx_auth_tokens_expires_at ON auth_tokens(expires_at);

CREATE INDEX IF NOT EXISTS idx_auth_tokens_token_active ON auth_tokens(token, revoked_at, expires_at);

CREATE INDEX IF NOT EXISTS idx_simulations_owner_created ON simulations_v2(owner_user_id, created_at);

CREATE INDEX IF NOT EXISTS idx_simulations_subject ON simulations_v2(subject);

CREATE INDEX IF NOT EXISTS idx_simulations_exam_year ON simulations_v2(exam_type, year);

CREATE INDEX IF NOT EXISTS idx_simulation_attempts_sim_submitted ON simulation_attempts_v2(simulation_id, submitted_at);

CREATE INDEX IF NOT EXISTS idx_simulation_attempts_user_submitted ON simulation_attempts_v2(user_id, submitted_at);

CREATE INDEX IF NOT EXISTS idx_simulation_answers_attempt_question ON simulation_attempt_answers_v2(attempt_id, question_number);

CREATE INDEX IF NOT EXISTS idx_hook_events_user_created ON hook_activity_events(user_id, created_at);

CREATE INDEX IF NOT EXISTS idx_hook_events_event_type ON hook_activity_events(event_type);

CREATE TABLE IF NOT EXISTS user_daily_credit_usage (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    usage_date TEXT NOT NULL,
    credits_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(user_id, usage_date)
    );

CREATE TABLE IF NOT EXISTS guest_daily_credit_usage (
    id BIGSERIAL PRIMARY KEY,
    guest_key TEXT NOT NULL,
    usage_date TEXT NOT NULL,
    credits_used INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(guest_key, usage_date)
    );

CREATE INDEX IF NOT EXISTS idx_user_daily_credit_usage_user_date
    ON user_daily_credit_usage(user_id, usage_date);

CREATE INDEX IF NOT EXISTS idx_guest_daily_credit_usage_guest_date
    ON guest_daily_credit_usage(guest_key, usage_date);

ALTER TABLE users ADD COLUMN IF NOT EXISTS email_verified INTEGER NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS email_verification_tokens (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    sent_at TEXT NOT NULL,
    verified_at TEXT
    );

CREATE INDEX IF NOT EXISTS idx_email_verification_user_id
    ON email_verification_tokens(user_id);

CREATE INDEX IF NOT EXISTS idx_email_verification_token
    ON email_verification_tokens(token);

CREATE TABLE IF NOT EXISTS exams_catalog (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    year INTEGER NOT NULL,
    title TEXT NOT NULL,
    total_questions INTEGER NOT NULL,
    has_answer_key INTEGER NOT NULL DEFAULT 0,
    official_page_url TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(source, year)
    );

CREATE TABLE IF NOT EXISTS exam_days (
    id BIGSERIAL PRIMARY KEY,
    exam_id BIGINT NOT NULL REFERENCES exams_catalog(id) ON DELETE CASCADE,
    label TEXT NOT NULL,
    day_order INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(exam_id, day_order)
    );

CREATE TABLE IF NOT EXISTS exam_booklets (
    id BIGSERIAL PRIMARY KEY,
    day_id BIGINT NOT NULL REFERENCES exam_days(id) ON DELETE CASCADE,
    color TEXT NOT NULL,
    pdf_url TEXT,
    answer_key_url TEXT,
    official_page_url TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(day_id, color)
    );

CREATE TABLE IF NOT EXISTS exam_answer_keys (
    id BIGSERIAL PRIMARY KEY,
    exam_id BIGINT NOT NULL UNIQUE REFERENCES exams_catalog(id) ON DELETE CASCADE,
    answers_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
    );

CREATE TABLE IF NOT EXISTS exam_attempts (
    id BIGSERIAL PRIMARY KEY,
    exam_id BIGINT NOT NULL REFERENCES exams_catalog(id) ON DELETE CASCADE,
    user_id BIGINT,
    submitted_at TEXT NOT NULL,
    score_percentage DOUBLE PRECISION NOT NULL,
    correct_answers INTEGER NOT NULL,
    wrong_answers INTEGER NOT NULL,
    unanswered_count INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    time_spent_seconds DOUBLE PRECISION,
    answers_json TEXT NOT NULL,
    subject_breakdown_json TEXT NOT NULL,
    wrong_questions_json TEXT NOT NULL
    );

CREATE INDEX IF NOT EXISTS idx_exam_attempts_exam_submitted ON exam_attempts(exam_id, submitted_at);

CREATE INDEX IF NOT EXISTS idx_exam_attempts_user_submitted ON exam_attempts(user_id, submitted_at);
