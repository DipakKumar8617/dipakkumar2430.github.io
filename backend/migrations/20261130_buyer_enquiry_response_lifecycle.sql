-- Buyer enquiry response lifecycle
ALTER TABLE buyer_enquiries
    ADD COLUMN staff_response TEXT NULL,
    ADD COLUMN responded_at DATETIME NULL,
    ADD COLUMN responded_by_account_id INT NULL,
    ADD COLUMN updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    ADD CONSTRAINT fk_buyer_enquiries_responded_by
        FOREIGN KEY (responded_by_account_id)
        REFERENCES user_accounts(id)
        ON DELETE SET NULL;
