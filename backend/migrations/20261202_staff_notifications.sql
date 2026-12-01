-- Account-owned staff notification inbox.
CREATE TABLE staff_notifications (
    id INT NOT NULL AUTO_INCREMENT,
    account_id INT NOT NULL,
    organization_id INT NULL,
    property_listing_id INT NULL,
    category VARCHAR(40) NOT NULL,
    title VARCHAR(180) NOT NULL,
    message VARCHAR(500) NOT NULL,
    target_url VARCHAR(500) NULL,
    event_key VARCHAR(180) NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    read_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_staff_notifications_event_key UNIQUE (event_key),
    CONSTRAINT fk_staff_notifications_account
        FOREIGN KEY (account_id) REFERENCES user_accounts(id) ON DELETE CASCADE,
    CONSTRAINT fk_staff_notifications_organization
        FOREIGN KEY (organization_id) REFERENCES developer_organizations(id) ON DELETE SET NULL,
    CONSTRAINT fk_staff_notifications_property
        FOREIGN KEY (property_listing_id) REFERENCES property_listings(id) ON DELETE SET NULL,
    INDEX ix_staff_notifications_account_read_created (account_id, is_read, created_at),
    INDEX ix_staff_notifications_property_created (property_listing_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
