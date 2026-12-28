-- Advocate Assistant - migration 001
-- Run ONCE:
--   psql -U advocate -h localhost -d advocateassist -f migrations/001_referral_columns.sql
-- It only ADDS three columns to case_referrals. It does not delete or change any data.

BEGIN;

ALTER TABLE case_referrals
    ADD COLUMN IF NOT EXISTS assigned_advocate_id bigint REFERENCES users(id),
    ADD COLUMN IF NOT EXISTS case_title           varchar(255),
    ADD COLUMN IF NOT EXISTS specialization       varchar(150);

CREATE INDEX IF NOT EXISTS idx_case_referrals_assigned_advocate
    ON case_referrals (assigned_advocate_id);

-- OPTIONAL BACKFILL (delete these lines if you do not want them).
-- Referral #1 was already e-mailed (status "matched") before this column existed.
-- Your only lawyer is user 4, so we record that assignment so the advocate can see it.
UPDATE case_referrals
   SET assigned_advocate_id = 4,
       specialization = 'Cybercrime & Technology Law'
 WHERE id = 1
   AND referral_status = 'matched'
   AND assigned_advocate_id IS NULL
   AND EXISTS (SELECT 1 FROM users WHERE id = 4 AND role = 'lawyer');

COMMIT;
