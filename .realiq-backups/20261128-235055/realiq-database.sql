-- MySQL dump 10.13  Distrib 8.4.9, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: realiq
-- ------------------------------------------------------
-- Server version	8.4.9

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `alembic_version`
--

DROP TABLE IF EXISTS `alembic_version`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `alembic_version` (
  `version_num` varchar(32) NOT NULL,
  PRIMARY KEY (`version_num`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alembic_version`
--

LOCK TABLES `alembic_version` WRITE;
/*!40000 ALTER TABLE `alembic_version` DISABLE KEYS */;
INSERT INTO `alembic_version` VALUES ('f4b8c2d91a70');
/*!40000 ALTER TABLE `alembic_version` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_identities`
--

DROP TABLE IF EXISTS `auth_identities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_identities` (
  `id` int NOT NULL AUTO_INCREMENT,
  `account_id` int NOT NULL,
  `provider` varchar(30) NOT NULL,
  `provider_subject` varchar(255) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_auth_identity_provider_subject` (`provider`,`provider_subject`),
  KEY `ix_auth_identities_account_id` (`account_id`),
  CONSTRAINT `fk_auth_identities_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_identities`
--

LOCK TABLES `auth_identities` WRITE;
/*!40000 ALTER TABLE `auth_identities` DISABLE KEYS */;
INSERT INTO `auth_identities` VALUES (1,2,'google','100210226048649852263','2026-11-09 14:24:45'),(2,3,'local_password','3','2026-11-09 18:05:31'),(3,4,'local_password','4','2026-11-09 21:34:43'),(4,5,'local_password','5','2026-11-27 01:41:56');
/*!40000 ALTER TABLE `auth_identities` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `bookings`
--

DROP TABLE IF EXISTS `bookings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `bookings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `transaction_id` int NOT NULL,
  `inventory_item_id` int NOT NULL,
  `inventory_hold_id` int NOT NULL,
  `buyer_account_id` int NOT NULL,
  `agreed_amount` decimal(14,2) DEFAULT NULL,
  `currency` varchar(3) NOT NULL DEFAULT 'INR',
  `status` varchar(20) NOT NULL DEFAULT 'requested',
  `expires_at` datetime NOT NULL,
  `active_inventory_item_id` int GENERATED ALWAYS AS ((case when (`status` in (_utf8mb4'requested',_utf8mb4'awaiting_payment',_utf8mb4'confirmed')) then `inventory_item_id` else NULL end)) STORED,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_booking_transaction` (`transaction_id`),
  UNIQUE KEY `uq_booking_inventory_hold` (`inventory_hold_id`),
  UNIQUE KEY `uq_booking_active_inventory_item` (`active_inventory_item_id`),
  KEY `fk_booking_inventory_item` (`inventory_item_id`),
  KEY `ix_booking_buyer_created` (`buyer_account_id`,`created_at`),
  CONSTRAINT `fk_booking_buyer` FOREIGN KEY (`buyer_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_booking_inventory_hold` FOREIGN KEY (`inventory_hold_id`) REFERENCES `inventory_holds` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_booking_inventory_item` FOREIGN KEY (`inventory_item_id`) REFERENCES `property_inventory_items` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_booking_transaction` FOREIGN KEY (`transaction_id`) REFERENCES `real_estate_transactions` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_booking_agreed_amount_positive` CHECK (((`agreed_amount` is null) or (`agreed_amount` > 0))),
  CONSTRAINT `ck_booking_status` CHECK ((`status` in (_utf8mb4'requested',_utf8mb4'awaiting_payment',_utf8mb4'confirmed',_utf8mb4'cancelled',_utf8mb4'expired')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `bookings`
--

LOCK TABLES `bookings` WRITE;
/*!40000 ALTER TABLE `bookings` DISABLE KEYS */;
/*!40000 ALTER TABLE `bookings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `buyer_enquiries`
--

DROP TABLE IF EXISTS `buyer_enquiries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `buyer_enquiries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `city` varchar(100) NOT NULL,
  `state` varchar(100) NOT NULL,
  `status` varchar(30) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `account_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_buyer_enquiries_email` (`email`),
  KEY `ix_buyer_enquiries_phone` (`phone`),
  KEY `ix_buyer_enquiries_account_id` (`account_id`),
  CONSTRAINT `fk_buyer_enquiries_account` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `buyer_enquiries`
--

LOCK TABLES `buyer_enquiries` WRITE;
/*!40000 ALTER TABLE `buyer_enquiries` DISABLE KEYS */;
/*!40000 ALTER TABLE `buyer_enquiries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `buyer_profiles`
--

DROP TABLE IF EXISTS `buyer_profiles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `buyer_profiles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `auth_provider` varchar(30) NOT NULL,
  `auth_subject` varchar(255) NOT NULL,
  `buyer_type` varchar(30) NOT NULL,
  `full_name` varchar(160) DEFAULT NULL,
  `country_of_residence` varchar(100) DEFAULT NULL,
  `timezone` varchar(80) DEFAULT NULL,
  `preferred_city` varchar(100) DEFAULT NULL,
  `purchase_purpose` varchar(30) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  `account_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_buyer_profile_auth_identity` (`auth_provider`,`auth_subject`),
  UNIQUE KEY `uq_buyer_profile_account` (`account_id`),
  CONSTRAINT `fk_buyer_profiles_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_buyer_profile_type` CHECK ((`buyer_type` in (_utf8mb4'indian_resident',_utf8mb4'nri_overseas')))
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `buyer_profiles`
--

LOCK TABLES `buyer_profiles` WRITE;
/*!40000 ALTER TABLE `buyer_profiles` DISABLE KEYS */;
INSERT INTO `buyer_profiles` VALUES (1,'google','100210226048649852263','indian_resident','Rounit Kumar','India','Asia/Kolkata','kolkata','self_use','2026-11-01 20:57:14','2026-11-01 21:39:21',2),(2,'local_password','5','indian_resident','RAUNIT KUMAR','India','Asia/Kolkata','South 24 Parganas','self_use','2026-11-27 02:10:49','2026-11-27 02:10:49',5);
/*!40000 ALTER TABLE `buyer_profiles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `buyer_site_visits`
--

DROP TABLE IF EXISTS `buyer_site_visits`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `buyer_site_visits` (
  `id` int NOT NULL AUTO_INCREMENT,
  `account_id` int NOT NULL,
  `property_listing_id` int NOT NULL,
  `scheduled_at` datetime NOT NULL,
  `message` varchar(1000) DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'requested',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ix_buyer_site_visits_account_scheduled_at` (`account_id`,`scheduled_at`),
  KEY `ix_buyer_site_visits_property_listing_id` (`property_listing_id`),
  CONSTRAINT `fk_buyer_site_visits_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_buyer_site_visits_listing_id_property_listings` FOREIGN KEY (`property_listing_id`) REFERENCES `property_listings` (`id`) ON DELETE CASCADE,
  CONSTRAINT `ck_buyer_site_visits_status` CHECK ((`status` in (_utf8mb4'requested',_utf8mb4'confirmed',_utf8mb4'completed',_utf8mb4'cancelled',_utf8mb4'rejected')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `buyer_site_visits`
--

LOCK TABLES `buyer_site_visits` WRITE;
/*!40000 ALTER TABLE `buyer_site_visits` DISABLE KEYS */;
/*!40000 ALTER TABLE `buyer_site_visits` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `commission_ledger_entries`
--

DROP TABLE IF EXISTS `commission_ledger_entries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `commission_ledger_entries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `channel_partner_account_id` int NOT NULL,
  `transaction_id` int NOT NULL,
  `payment_attempt_id` int NOT NULL,
  `source_payment_ledger_entry_id` int NOT NULL,
  `original_accrual_id` int DEFAULT NULL,
  `commission_rule_id` int DEFAULT NULL,
  `entry_type` varchar(20) NOT NULL,
  `basis_amount` decimal(14,2) NOT NULL,
  `amount` decimal(14,2) NOT NULL,
  `rate_bps` int NOT NULL,
  `currency` varchar(3) NOT NULL,
  `approval_status` varchar(20) NOT NULL DEFAULT 'pending',
  `reviewed_by_account_id` int DEFAULT NULL,
  `reviewed_at` datetime DEFAULT NULL,
  `review_note` varchar(500) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_commission_ledger_source_payment_entry` (`source_payment_ledger_entry_id`),
  KEY `fk_commission_ledger_transaction` (`transaction_id`),
  KEY `fk_commission_ledger_payment_attempt` (`payment_attempt_id`),
  KEY `fk_commission_ledger_original_accrual` (`original_accrual_id`),
  KEY `fk_commission_ledger_rule` (`commission_rule_id`),
  KEY `fk_commission_ledger_reviewer` (`reviewed_by_account_id`),
  KEY `ix_commission_ledger_cp_created` (`channel_partner_account_id`,`created_at`),
  KEY `ix_commission_ledger_approval_created` (`approval_status`,`created_at`),
  CONSTRAINT `fk_commission_ledger_channel_partner` FOREIGN KEY (`channel_partner_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_original_accrual` FOREIGN KEY (`original_accrual_id`) REFERENCES `commission_ledger_entries` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_payment_attempt` FOREIGN KEY (`payment_attempt_id`) REFERENCES `payment_attempts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_reviewer` FOREIGN KEY (`reviewed_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_rule` FOREIGN KEY (`commission_rule_id`) REFERENCES `commission_rules` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_source_payment_entry` FOREIGN KEY (`source_payment_ledger_entry_id`) REFERENCES `payment_ledger_entries` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_commission_ledger_transaction` FOREIGN KEY (`transaction_id`) REFERENCES `real_estate_transactions` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_commission_ledger_approval_status` CHECK ((`approval_status` in (_utf8mb4'pending',_utf8mb4'approved',_utf8mb4'rejected'))),
  CONSTRAINT `ck_commission_ledger_entry_type` CHECK ((`entry_type` in (_utf8mb4'accrual',_utf8mb4'reversal'))),
  CONSTRAINT `ck_commission_ledger_positive_amounts` CHECK (((`amount` > 0) and (`basis_amount` > 0))),
  CONSTRAINT `ck_commission_ledger_rate_bps` CHECK (((`rate_bps` >= 0) and (`rate_bps` <= 10000)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `commission_ledger_entries`
--

LOCK TABLES `commission_ledger_entries` WRITE;
/*!40000 ALTER TABLE `commission_ledger_entries` DISABLE KEYS */;
/*!40000 ALTER TABLE `commission_ledger_entries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `commission_rules`
--

DROP TABLE IF EXISTS `commission_rules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `commission_rules` (
  `id` int NOT NULL AUTO_INCREMENT,
  `rate_bps` int NOT NULL,
  `currency` varchar(3) NOT NULL,
  `starts_at` datetime NOT NULL,
  `ends_at` datetime DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `created_by_account_id` int NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `fk_commission_rules_created_by_account` (`created_by_account_id`),
  KEY `ix_commission_rules_effective` (`is_active`,`starts_at`,`ends_at`),
  CONSTRAINT `fk_commission_rules_created_by_account` FOREIGN KEY (`created_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_commission_rules_effective_window` CHECK (((`ends_at` is null) or (`ends_at` > `starts_at`))),
  CONSTRAINT `ck_commission_rules_rate_bps` CHECK (((`rate_bps` >= 0) and (`rate_bps` <= 10000)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `commission_rules`
--

LOCK TABLES `commission_rules` WRITE;
/*!40000 ALTER TABLE `commission_rules` DISABLE KEYS */;
/*!40000 ALTER TABLE `commission_rules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `developer_organization_audit_logs`
--

DROP TABLE IF EXISTS `developer_organization_audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `developer_organization_audit_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `organization_id` int NOT NULL,
  `actor_account_id` int NOT NULL,
  `target_account_id` int DEFAULT NULL,
  `action` varchar(64) NOT NULL,
  `details` json DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `fk_developer_org_audit_target` (`target_account_id`),
  KEY `ix_developer_org_audit_actor_created_at` (`actor_account_id`,`created_at`),
  KEY `ix_developer_org_audit_org_created_at` (`organization_id`,`created_at`),
  CONSTRAINT `fk_developer_org_audit_actor` FOREIGN KEY (`actor_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_developer_org_audit_organization` FOREIGN KEY (`organization_id`) REFERENCES `developer_organizations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_developer_org_audit_target` FOREIGN KEY (`target_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `developer_organization_audit_logs`
--

LOCK TABLES `developer_organization_audit_logs` WRITE;
/*!40000 ALTER TABLE `developer_organization_audit_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `developer_organization_audit_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `developer_organization_memberships`
--

DROP TABLE IF EXISTS `developer_organization_memberships`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `developer_organization_memberships` (
  `id` int NOT NULL AUTO_INCREMENT,
  `organization_id` int NOT NULL,
  `account_id` int NOT NULL,
  `role` varchar(30) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'active',
  `created_by_account_id` int NOT NULL,
  `joined_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_developer_org_memberships_org_account` (`organization_id`,`account_id`),
  KEY `fk_developer_org_memberships_creator` (`created_by_account_id`),
  KEY `ix_developer_org_memberships_account_status` (`account_id`,`status`),
  KEY `ix_developer_org_memberships_org_status` (`organization_id`,`status`),
  CONSTRAINT `fk_developer_org_memberships_account` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_developer_org_memberships_creator` FOREIGN KEY (`created_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_developer_org_memberships_organization` FOREIGN KEY (`organization_id`) REFERENCES `developer_organizations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_developer_org_memberships_role` CHECK ((`role` in (_utf8mb4'owner',_utf8mb4'admin',_utf8mb4'inventory_manager',_utf8mb4'viewer'))),
  CONSTRAINT `ck_developer_org_memberships_status` CHECK ((`status` in (_utf8mb4'active',_utf8mb4'suspended',_utf8mb4'removed')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `developer_organization_memberships`
--

LOCK TABLES `developer_organization_memberships` WRITE;
/*!40000 ALTER TABLE `developer_organization_memberships` DISABLE KEYS */;
/*!40000 ALTER TABLE `developer_organization_memberships` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `developer_organizations`
--

DROP TABLE IF EXISTS `developer_organizations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `developer_organizations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `legal_name` varchar(200) NOT NULL,
  `display_name` varchar(200) DEFAULT NULL,
  `entity_type` varchar(30) NOT NULL,
  `registration_number` varchar(100) DEFAULT NULL,
  `country_code` varchar(2) NOT NULL,
  `registered_address` text NOT NULL,
  `city` varchar(100) NOT NULL,
  `state` varchar(100) NOT NULL,
  `postal_code` varchar(20) NOT NULL,
  `contact_email` varchar(254) NOT NULL,
  `contact_phone` varchar(20) NOT NULL,
  `website` varchar(255) DEFAULT NULL,
  `verification_status` varchar(30) NOT NULL DEFAULT 'pending_verification',
  `submitted_by_account_id` int NOT NULL,
  `reviewed_by_account_id` int DEFAULT NULL,
  `reviewed_at` datetime DEFAULT NULL,
  `review_notes` text,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_developer_organizations_registration` (`country_code`,`entity_type`,`registration_number`),
  KEY `fk_developer_organizations_reviewer` (`reviewed_by_account_id`),
  KEY `fk_developer_organizations_submitter` (`submitted_by_account_id`),
  KEY `ix_developer_organizations_status_created_at` (`verification_status`,`created_at`),
  CONSTRAINT `fk_developer_organizations_reviewer` FOREIGN KEY (`reviewed_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_developer_organizations_submitter` FOREIGN KEY (`submitted_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_developer_organizations_entity_type` CHECK ((`entity_type` in (_utf8mb4'private_limited',_utf8mb4'public_limited',_utf8mb4'llp',_utf8mb4'partnership',_utf8mb4'proprietorship',_utf8mb4'other'))),
  CONSTRAINT `ck_developer_organizations_verification_status` CHECK ((`verification_status` in (_utf8mb4'pending_verification',_utf8mb4'verified',_utf8mb4'rejected',_utf8mb4'suspended')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `developer_organizations`
--

LOCK TABLES `developer_organizations` WRITE;
/*!40000 ALTER TABLE `developer_organizations` DISABLE KEYS */;
/*!40000 ALTER TABLE `developer_organizations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `inventory_holds`
--

DROP TABLE IF EXISTS `inventory_holds`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_holds` (
  `id` int NOT NULL AUTO_INCREMENT,
  `inventory_item_id` int NOT NULL,
  `buyer_account_id` int NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'active',
  `expires_at` datetime NOT NULL,
  `active_inventory_item_id` int GENERATED ALWAYS AS ((case when (`status` = _utf8mb4'active') then `inventory_item_id` else NULL end)) STORED,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_inventory_hold_active_item` (`active_inventory_item_id`),
  KEY `ix_inventory_hold_item_expiry` (`inventory_item_id`,`status`,`expires_at`),
  KEY `ix_inventory_hold_buyer_created` (`buyer_account_id`,`created_at`),
  CONSTRAINT `fk_inventory_hold_buyer` FOREIGN KEY (`buyer_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_inventory_hold_item` FOREIGN KEY (`inventory_item_id`) REFERENCES `property_inventory_items` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_inventory_hold_status` CHECK ((`status` in (_utf8mb4'active',_utf8mb4'converted',_utf8mb4'released',_utf8mb4'expired')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `inventory_holds`
--

LOCK TABLES `inventory_holds` WRITE;
/*!40000 ALTER TABLE `inventory_holds` DISABLE KEYS */;
/*!40000 ALTER TABLE `inventory_holds` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_attempts`
--

DROP TABLE IF EXISTS `payment_attempts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_attempts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `booking_id` int NOT NULL,
  `buyer_account_id` int NOT NULL,
  `provider` varchar(30) NOT NULL,
  `idempotency_key` varchar(128) NOT NULL,
  `provider_order_id` varchar(128) DEFAULT NULL,
  `provider_payment_id` varchar(128) DEFAULT NULL,
  `amount` decimal(14,2) NOT NULL,
  `currency` varchar(3) NOT NULL,
  `status` varchar(24) NOT NULL DEFAULT 'created',
  `failure_code` varchar(100) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payment_attempt_provider_idempotency` (`provider`,`idempotency_key`),
  UNIQUE KEY `uq_payment_attempt_provider_order` (`provider`,`provider_order_id`),
  UNIQUE KEY `uq_payment_attempt_provider_payment` (`provider`,`provider_payment_id`),
  KEY `fk_payment_attempt_buyer` (`buyer_account_id`),
  KEY `ix_payment_attempt_booking_created` (`booking_id`,`created_at`),
  KEY `ix_payment_attempt_status_created` (`status`,`created_at`),
  CONSTRAINT `fk_payment_attempt_booking` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_payment_attempt_buyer` FOREIGN KEY (`buyer_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_payment_attempt_amount_positive` CHECK ((`amount` > 0)),
  CONSTRAINT `ck_payment_attempt_status` CHECK ((`status` in (_utf8mb4'created',_utf8mb4'pending',_utf8mb4'authorized',_utf8mb4'captured',_utf8mb4'failed',_utf8mb4'cancelled',_utf8mb4'partially_refunded',_utf8mb4'refunded')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_attempts`
--

LOCK TABLES `payment_attempts` WRITE;
/*!40000 ALTER TABLE `payment_attempts` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_attempts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_ledger_entries`
--

DROP TABLE IF EXISTS `payment_ledger_entries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_ledger_entries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `payment_attempt_id` int NOT NULL,
  `provider` varchar(30) NOT NULL,
  `provider_transaction_id` varchar(128) NOT NULL,
  `entry_type` varchar(20) NOT NULL,
  `amount` decimal(14,2) NOT NULL,
  `currency` varchar(3) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payment_ledger_provider_transaction` (`provider`,`provider_transaction_id`),
  KEY `ix_payment_ledger_payment_created` (`payment_attempt_id`,`created_at`),
  CONSTRAINT `fk_payment_ledger_payment_attempt` FOREIGN KEY (`payment_attempt_id`) REFERENCES `payment_attempts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_payment_ledger_amount_positive` CHECK ((`amount` > 0)),
  CONSTRAINT `ck_payment_ledger_entry_type` CHECK ((`entry_type` in (_utf8mb4'capture',_utf8mb4'refund',_utf8mb4'reversal',_utf8mb4'chargeback')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_ledger_entries`
--

LOCK TABLES `payment_ledger_entries` WRITE;
/*!40000 ALTER TABLE `payment_ledger_entries` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_ledger_entries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_reconciliation_batches`
--

DROP TABLE IF EXISTS `payment_reconciliation_batches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_reconciliation_batches` (
  `id` int NOT NULL AUTO_INCREMENT,
  `provider` varchar(30) NOT NULL,
  `period_start` datetime NOT NULL,
  `period_end` datetime NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'running',
  `created_at` datetime NOT NULL DEFAULT (now()),
  `completed_at` datetime DEFAULT NULL,
  `idempotency_key` varchar(128) DEFAULT NULL,
  `statement_hash` varchar(64) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payment_reconciliation_provider_idempotency` (`provider`,`idempotency_key`),
  KEY `ix_payment_reconciliation_provider_created` (`provider`,`created_at`),
  CONSTRAINT `ck_payment_reconciliation_batch_status` CHECK ((`status` in (_utf8mb4'running',_utf8mb4'completed',_utf8mb4'failed')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_reconciliation_batches`
--

LOCK TABLES `payment_reconciliation_batches` WRITE;
/*!40000 ALTER TABLE `payment_reconciliation_batches` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_reconciliation_batches` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_reconciliation_items`
--

DROP TABLE IF EXISTS `payment_reconciliation_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_reconciliation_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `batch_id` int NOT NULL,
  `payment_attempt_id` int DEFAULT NULL,
  `provider_transaction_id` varchar(128) DEFAULT NULL,
  `outcome` varchar(24) NOT NULL,
  `expected_amount` decimal(14,2) DEFAULT NULL,
  `actual_amount` decimal(14,2) DEFAULT NULL,
  `currency` varchar(3) DEFAULT NULL,
  `details` json DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `ix_payment_reconciliation_item_batch` (`batch_id`),
  KEY `ix_payment_reconciliation_item_payment` (`payment_attempt_id`),
  CONSTRAINT `fk_payment_reconciliation_item_batch` FOREIGN KEY (`batch_id`) REFERENCES `payment_reconciliation_batches` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_payment_reconciliation_item_payment` FOREIGN KEY (`payment_attempt_id`) REFERENCES `payment_attempts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_payment_reconciliation_item_outcome` CHECK ((`outcome` in (_utf8mb4'matched',_utf8mb4'missing_internal',_utf8mb4'missing_provider',_utf8mb4'amount_mismatch',_utf8mb4'currency_mismatch')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_reconciliation_items`
--

LOCK TABLES `payment_reconciliation_items` WRITE;
/*!40000 ALTER TABLE `payment_reconciliation_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_reconciliation_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_refunds`
--

DROP TABLE IF EXISTS `payment_refunds`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_refunds` (
  `id` int NOT NULL AUTO_INCREMENT,
  `payment_attempt_id` int NOT NULL,
  `provider` varchar(40) NOT NULL,
  `idempotency_key` varchar(128) NOT NULL,
  `provider_refund_id` varchar(128) DEFAULT NULL,
  `amount` decimal(14,2) NOT NULL,
  `currency` varchar(3) NOT NULL,
  `status` varchar(20) NOT NULL,
  `failure_code` varchar(100) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payment_refund_provider_idempotency` (`provider`,`idempotency_key`),
  UNIQUE KEY `uq_payment_refund_provider_refund_id` (`provider`,`provider_refund_id`),
  KEY `ix_payment_refunds_payment_created` (`payment_attempt_id`,`created_at`),
  KEY `ix_payment_refunds_status_created` (`status`,`created_at`),
  CONSTRAINT `payment_refunds_ibfk_1` FOREIGN KEY (`payment_attempt_id`) REFERENCES `payment_attempts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_payment_refund_positive_amount` CHECK ((`amount` > 0)),
  CONSTRAINT `ck_payment_refund_status` CHECK ((`status` in (_utf8mb4'requested',_utf8mb4'submitted',_utf8mb4'pending',_utf8mb4'unknown',_utf8mb4'processed',_utf8mb4'failed')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_refunds`
--

LOCK TABLES `payment_refunds` WRITE;
/*!40000 ALTER TABLE `payment_refunds` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_refunds` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payment_webhook_events`
--

DROP TABLE IF EXISTS `payment_webhook_events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_webhook_events` (
  `id` int NOT NULL AUTO_INCREMENT,
  `provider` varchar(30) NOT NULL,
  `provider_event_id` varchar(160) NOT NULL,
  `event_type` varchar(120) NOT NULL,
  `payload_hash` varchar(64) NOT NULL,
  `signature_verified` tinyint(1) NOT NULL DEFAULT '0',
  `processing_status` varchar(20) NOT NULL DEFAULT 'received',
  `event_metadata` json DEFAULT NULL,
  `received_at` datetime NOT NULL DEFAULT (now()),
  `processed_at` datetime DEFAULT NULL,
  `error_code` varchar(100) DEFAULT NULL,
  `processing_started_at` datetime DEFAULT NULL,
  `processing_attempts` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payment_webhook_provider_event` (`provider`,`provider_event_id`),
  KEY `ix_payment_webhook_status_received` (`processing_status`,`received_at`),
  CONSTRAINT `ck_payment_webhook_processing_status` CHECK ((`processing_status` in (_utf8mb4'received',_utf8mb4'processing',_utf8mb4'processed',_utf8mb4'ignored',_utf8mb4'failed')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_webhook_events`
--

LOCK TABLES `payment_webhook_events` WRITE;
/*!40000 ALTER TABLE `payment_webhook_events` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_webhook_events` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `property_channel_partner_assignments`
--

DROP TABLE IF EXISTS `property_channel_partner_assignments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `property_channel_partner_assignments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `property_listing_id` int NOT NULL,
  `channel_partner_account_id` int NOT NULL,
  `assigned_by_account_id` int NOT NULL,
  `assigned_at` datetime NOT NULL DEFAULT (now()),
  `ended_at` datetime DEFAULT NULL,
  `ended_by_account_id` int DEFAULT NULL,
  `active_property_listing_id` int GENERATED ALWAYS AS ((case when (`ended_at` is null) then `property_listing_id` else NULL end)) STORED,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_property_cp_assignment_id_partner` (`id`,`channel_partner_account_id`),
  UNIQUE KEY `uq_property_cp_assignment_active_property` (`active_property_listing_id`),
  KEY `fk_property_cp_assignment_admin` (`assigned_by_account_id`),
  KEY `ix_property_cp_assignment_partner` (`channel_partner_account_id`),
  KEY `fk_property_cp_assignment_ended_by` (`ended_by_account_id`),
  KEY `ix_property_cp_assignment_property` (`property_listing_id`),
  CONSTRAINT `fk_property_cp_assignment_admin` FOREIGN KEY (`assigned_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_property_cp_assignment_ended_by` FOREIGN KEY (`ended_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_property_cp_assignment_partner` FOREIGN KEY (`channel_partner_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_property_cp_assignment_property` FOREIGN KEY (`property_listing_id`) REFERENCES `property_listings` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `property_channel_partner_assignments`
--

LOCK TABLES `property_channel_partner_assignments` WRITE;
/*!40000 ALTER TABLE `property_channel_partner_assignments` DISABLE KEYS */;
/*!40000 ALTER TABLE `property_channel_partner_assignments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `property_inventory_items`
--

DROP TABLE IF EXISTS `property_inventory_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `property_inventory_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `property_listing_id` int NOT NULL,
  `item_type` varchar(20) NOT NULL,
  `unit_code` varchar(50) DEFAULT NULL,
  `price_inr` bigint DEFAULT NULL,
  `bedrooms` int DEFAULT NULL,
  `area_sqft` int DEFAULT NULL,
  `availability_status` varchar(20) NOT NULL DEFAULT 'available',
  `single_property_listing_id` int GENERATED ALWAYS AS ((case when (`item_type` = _utf8mb4'single') then `property_listing_id` else NULL end)) STORED,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_property_inventory_id_listing` (`id`,`property_listing_id`),
  UNIQUE KEY `uq_property_inventory_listing_unit_code` (`property_listing_id`,`unit_code`),
  UNIQUE KEY `uq_property_inventory_single_listing` (`single_property_listing_id`),
  KEY `ix_property_inventory_listing` (`property_listing_id`),
  CONSTRAINT `fk_property_inventory_item_listing` FOREIGN KEY (`property_listing_id`) REFERENCES `property_listings` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_property_inventory_item_area` CHECK (((`area_sqft` is null) or (`area_sqft` > 0))),
  CONSTRAINT `ck_property_inventory_item_availability` CHECK ((`availability_status` in (_utf8mb4'available',_utf8mb4'reserved',_utf8mb4'sold'))),
  CONSTRAINT `ck_property_inventory_item_bedrooms` CHECK (((`bedrooms` is null) or (`bedrooms` >= 0))),
  CONSTRAINT `ck_property_inventory_item_price` CHECK (((`price_inr` is null) or (`price_inr` >= 0))),
  CONSTRAINT `ck_property_inventory_item_type` CHECK ((`item_type` in (_utf8mb4'single',_utf8mb4'unit'))),
  CONSTRAINT `ck_property_inventory_item_unit_code` CHECK ((((`item_type` = _utf8mb4'single') and (`unit_code` is null)) or ((`item_type` = _utf8mb4'unit') and (`unit_code` is not null))))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `property_inventory_items`
--

LOCK TABLES `property_inventory_items` WRITE;
/*!40000 ALTER TABLE `property_inventory_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `property_inventory_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `property_listings`
--

DROP TABLE IF EXISTS `property_listings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `property_listings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(180) NOT NULL,
  `property_type` varchar(30) NOT NULL,
  `city` varchar(100) NOT NULL,
  `state` varchar(100) NOT NULL,
  `price_inr` bigint DEFAULT NULL,
  `bedrooms` int DEFAULT NULL,
  `area_sqft` int DEFAULT NULL,
  `description` text,
  `image_url` varchar(500) DEFAULT NULL,
  `availability_status` varchar(20) NOT NULL,
  `is_published` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `developer_organization_id` int DEFAULT NULL,
  `inventory_mode` varchar(20) NOT NULL DEFAULT 'single',
  PRIMARY KEY (`id`),
  KEY `ix_property_listings_city` (`city`),
  KEY `ix_property_listings_developer_organization_id` (`developer_organization_id`),
  CONSTRAINT `fk_property_listings_developer_organization` FOREIGN KEY (`developer_organization_id`) REFERENCES `developer_organizations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_property_listing_area` CHECK (((`area_sqft` is null) or (`area_sqft` > 0))),
  CONSTRAINT `ck_property_listing_availability` CHECK ((`availability_status` in (_utf8mb4'available',_utf8mb4'reserved',_utf8mb4'sold'))),
  CONSTRAINT `ck_property_listing_bedrooms` CHECK (((`bedrooms` is null) or (`bedrooms` >= 0))),
  CONSTRAINT `ck_property_listing_inventory_mode` CHECK ((`inventory_mode` in (_utf8mb4'single',_utf8mb4'multi_unit'))),
  CONSTRAINT `ck_property_listing_price` CHECK (((`price_inr` is null) or (`price_inr` >= 0))),
  CONSTRAINT `ck_property_listing_type` CHECK ((`property_type` in (_utf8mb4'apartment',_utf8mb4'villa',_utf8mb4'plot',_utf8mb4'commercial',_utf8mb4'other')))
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `property_listings`
--

LOCK TABLES `property_listings` WRITE;
/*!40000 ALTER TABLE `property_listings` DISABLE KEYS */;
INSERT INTO `property_listings` VALUES (1,'DEMO • Meridian Heights','apartment','Kolkata','West Bengal',19200000,3,1420,'Contemporary 3 BHK sample apartment in New Town. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(2,'DEMO • Orchid Residences','apartment','Kolkata','West Bengal',34000000,4,2180,'Spacious 4 BHK sample residence in Rajarhat. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600599761598-3b6c9e8c7f7a?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(3,'DEMO • Birchwood Court','apartment','Kolkata','West Bengal',9400000,2,980,'Practical 2 BHK sample home near EM Bypass. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(4,'DEMO • The Royal Courtyard','villa','Kolkata','West Bengal',52500000,4,3100,'Luxury-style sample villa in Alipore. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(5,'DEMO • Lakeview Terraces','apartment','Kolkata','West Bengal',21800000,3,1650,'Premium sample 3 BHK near Ballygunge. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(6,'DEMO • Urban Nest','apartment','Kolkata','West Bengal',7800000,2,1050,'Modern sample 2 BHK in Salt Lake. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600047509807-ba8f99d2cdde?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(7,'DEMO • Skyline One','apartment','Kolkata','West Bengal',15600000,3,1325,'High-rise sample 3 BHK in New Town. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600607687644-c7171b42498f?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(8,'DEMO • Greenfield Villas','villa','Kolkata','West Bengal',28500000,4,2600,'Family-sized sample villa in Rajarhat. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(9,'DEMO • Parkside Living','apartment','Kolkata','West Bengal',11200000,3,1250,'Well-planned sample 3 BHK in Tollygunge. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600607688969-a5bfcd646154?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single'),(10,'DEMO • The Address','apartment','Kolkata','West Bengal',6200000,2,890,'Affordable sample 2 BHK in Behala. DEMO LISTING — not a verified property offer.','https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=85','available',1,'2026-11-24 19:51:46',NULL,'single');
/*!40000 ALTER TABLE `property_listings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `property_shortlists`
--

DROP TABLE IF EXISTS `property_shortlists`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `property_shortlists` (
  `id` int NOT NULL AUTO_INCREMENT,
  `account_id` int NOT NULL,
  `property_listing_id` int NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_property_shortlist_account_listing` (`account_id`,`property_listing_id`),
  KEY `ix_property_shortlists_property_listing_id` (`property_listing_id`),
  CONSTRAINT `fk_property_shortlists_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_property_shortlists_listing_id_property_listings` FOREIGN KEY (`property_listing_id`) REFERENCES `property_listings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `property_shortlists`
--

LOCK TABLES `property_shortlists` WRITE;
/*!40000 ALTER TABLE `property_shortlists` DISABLE KEYS */;
INSERT INTO `property_shortlists` VALUES (1,5,10,'2026-11-27 01:42:17');
/*!40000 ALTER TABLE `property_shortlists` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `real_estate_transactions`
--

DROP TABLE IF EXISTS `real_estate_transactions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `real_estate_transactions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `buyer_account_id` int NOT NULL,
  `property_listing_id` int NOT NULL,
  `inventory_item_id` int NOT NULL,
  `developer_organization_id` int DEFAULT NULL,
  `channel_partner_assignment_id` int DEFAULT NULL,
  `channel_partner_account_id` int DEFAULT NULL,
  `transaction_type` varchar(30) NOT NULL,
  `status` varchar(30) NOT NULL DEFAULT 'initiated',
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `fk_real_estate_transaction_cp_snapshot_assignment` (`channel_partner_assignment_id`,`channel_partner_account_id`),
  KEY `fk_real_estate_transaction_inventory_listing` (`inventory_item_id`,`property_listing_id`),
  KEY `ix_real_estate_transaction_buyer_created` (`buyer_account_id`,`created_at`),
  KEY `ix_real_estate_transaction_cp_status` (`channel_partner_account_id`,`status`),
  KEY `ix_real_estate_transaction_developer_status` (`developer_organization_id`,`status`),
  KEY `ix_real_estate_transaction_inventory_status` (`inventory_item_id`,`status`),
  CONSTRAINT `fk_real_estate_transaction_buyer` FOREIGN KEY (`buyer_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_real_estate_transaction_cp_account` FOREIGN KEY (`channel_partner_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_real_estate_transaction_cp_snapshot_assignment` FOREIGN KEY (`channel_partner_assignment_id`, `channel_partner_account_id`) REFERENCES `property_channel_partner_assignments` (`id`, `channel_partner_account_id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_real_estate_transaction_developer` FOREIGN KEY (`developer_organization_id`) REFERENCES `developer_organizations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_real_estate_transaction_inventory_listing` FOREIGN KEY (`inventory_item_id`, `property_listing_id`) REFERENCES `property_inventory_items` (`id`, `property_listing_id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_real_estate_transaction_cp_snapshot` CHECK ((((`channel_partner_assignment_id` is null) and (`channel_partner_account_id` is null)) or ((`channel_partner_assignment_id` is not null) and (`channel_partner_account_id` is not null)))),
  CONSTRAINT `ck_real_estate_transaction_status` CHECK ((`status` in (_utf8mb4'initiated',_utf8mb4'under_review',_utf8mb4'negotiating',_utf8mb4'terms_agreed',_utf8mb4'booking_pending',_utf8mb4'booked',_utf8mb4'completed',_utf8mb4'cancelled',_utf8mb4'rejected',_utf8mb4'expired'))),
  CONSTRAINT `ck_real_estate_transaction_type` CHECK ((`transaction_type` in (_utf8mb4'direct_booking',_utf8mb4'negotiation')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `real_estate_transactions`
--

LOCK TABLES `real_estate_transactions` WRITE;
/*!40000 ALTER TABLE `real_estate_transactions` DISABLE KEYS */;
/*!40000 ALTER TABLE `real_estate_transactions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recently_viewed_properties`
--

DROP TABLE IF EXISTS `recently_viewed_properties`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recently_viewed_properties` (
  `id` int NOT NULL AUTO_INCREMENT,
  `account_id` int NOT NULL,
  `property_listing_id` int NOT NULL,
  `viewed_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_recently_viewed_account_listing` (`account_id`,`property_listing_id`),
  KEY `ix_recently_viewed_account_viewed_at` (`account_id`,`viewed_at`),
  KEY `ix_recently_viewed_properties_property_listing_id` (`property_listing_id`),
  CONSTRAINT `fk_recently_viewed_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_recently_viewed_listing_id_property_listings` FOREIGN KEY (`property_listing_id`) REFERENCES `property_listings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recently_viewed_properties`
--

LOCK TABLES `recently_viewed_properties` WRITE;
/*!40000 ALTER TABLE `recently_viewed_properties` DISABLE KEYS */;
INSERT INTO `recently_viewed_properties` VALUES (1,5,10,'2026-11-27 18:58:15'),(2,5,9,'2026-11-27 13:25:15'),(3,5,4,'2026-11-28 00:37:13'),(4,5,7,'2026-11-28 23:10:20');
/*!40000 ALTER TABLE `recently_viewed_properties` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `saved_property_searches`
--

DROP TABLE IF EXISTS `saved_property_searches`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `saved_property_searches` (
  `id` int NOT NULL AUTO_INCREMENT,
  `account_id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `criteria` json NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_saved_property_search_account_name` (`account_id`,`name`),
  CONSTRAINT `fk_saved_property_searches_account_id_user_accounts` FOREIGN KEY (`account_id`) REFERENCES `user_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `saved_property_searches`
--

LOCK TABLES `saved_property_searches` WRITE;
/*!40000 ALTER TABLE `saved_property_searches` DISABLE KEYS */;
/*!40000 ALTER TABLE `saved_property_searches` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `staff_audit_logs`
--

DROP TABLE IF EXISTS `staff_audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `staff_audit_logs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `actor_account_id` int NOT NULL,
  `target_account_id` int DEFAULT NULL,
  `invitation_id` int DEFAULT NULL,
  `action` varchar(64) NOT NULL,
  `details` json DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `fk_staff_audit_logs_actor_user_accounts` (`actor_account_id`),
  KEY `fk_staff_audit_logs_invitation_staff_invitations` (`invitation_id`),
  KEY `ix_staff_audit_logs_created_at` (`created_at`),
  KEY `ix_staff_audit_logs_target_created_at` (`target_account_id`,`created_at`),
  CONSTRAINT `fk_staff_audit_logs_actor_user_accounts` FOREIGN KEY (`actor_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_staff_audit_logs_invitation_staff_invitations` FOREIGN KEY (`invitation_id`) REFERENCES `staff_invitations` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_staff_audit_logs_target_user_accounts` FOREIGN KEY (`target_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `staff_audit_logs`
--

LOCK TABLES `staff_audit_logs` WRITE;
/*!40000 ALTER TABLE `staff_audit_logs` DISABLE KEYS */;
INSERT INTO `staff_audit_logs` VALUES (1,3,4,NULL,'staff.deactivated','{\"role\": \"developer\"}','2026-11-09 22:22:04'),(2,3,4,NULL,'staff.activated','{\"role\": \"developer\"}','2026-11-09 22:22:08');
/*!40000 ALTER TABLE `staff_audit_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `staff_invitations`
--

DROP TABLE IF EXISTS `staff_invitations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `staff_invitations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `email` varchar(254) NOT NULL,
  `role` varchar(30) NOT NULL,
  `token_hash` varchar(64) NOT NULL,
  `invited_by_account_id` int NOT NULL,
  `expires_at` datetime NOT NULL,
  `accepted_at` datetime DEFAULT NULL,
  `revoked_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_staff_invitations_token_hash` (`token_hash`),
  KEY `fk_staff_invitations_invited_by_user_accounts` (`invited_by_account_id`),
  KEY `ix_staff_invitations_email_created_at` (`email`,`created_at`),
  CONSTRAINT `fk_staff_invitations_invited_by_user_accounts` FOREIGN KEY (`invited_by_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_staff_invitations_role` CHECK ((`role` in (_utf8mb4'developer',_utf8mb4'channel partner'))),
  CONSTRAINT `ck_staff_invitations_terminal_state` CHECK (((`accepted_at` is null) or (`revoked_at` is null)))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `staff_invitations`
--

LOCK TABLES `staff_invitations` WRITE;
/*!40000 ALTER TABLE `staff_invitations` DISABLE KEYS */;
INSERT INTO `staff_invitations` VALUES (1,'test.123@example.com','developer','19a8305e3a99c2d91608b6861113625355e2b70da65241b3ff7f59c00c0014b4',3,'2026-11-10 16:01:04','2026-11-09 16:04:43',NULL,'2026-11-09 21:31:04');
/*!40000 ALTER TABLE `staff_invitations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `transaction_events`
--

DROP TABLE IF EXISTS `transaction_events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `transaction_events` (
  `id` int NOT NULL AUTO_INCREMENT,
  `transaction_id` int NOT NULL,
  `actor_account_id` int DEFAULT NULL,
  `event_type` varchar(50) NOT NULL,
  `from_status` varchar(30) DEFAULT NULL,
  `to_status` varchar(30) DEFAULT NULL,
  `details` json NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  KEY `ix_transaction_event_actor_created` (`actor_account_id`,`created_at`),
  KEY `ix_transaction_event_transaction_created` (`transaction_id`,`created_at`),
  CONSTRAINT `fk_transaction_event_actor` FOREIGN KEY (`actor_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_transaction_event_transaction` FOREIGN KEY (`transaction_id`) REFERENCES `real_estate_transactions` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_transaction_event_from_status` CHECK (((`from_status` is null) or (`from_status` in (_utf8mb4'initiated',_utf8mb4'under_review',_utf8mb4'negotiating',_utf8mb4'terms_agreed',_utf8mb4'booking_pending',_utf8mb4'booked',_utf8mb4'completed',_utf8mb4'cancelled',_utf8mb4'rejected',_utf8mb4'expired')))),
  CONSTRAINT `ck_transaction_event_to_status` CHECK (((`to_status` is null) or (`to_status` in (_utf8mb4'initiated',_utf8mb4'under_review',_utf8mb4'negotiating',_utf8mb4'terms_agreed',_utf8mb4'booking_pending',_utf8mb4'booked',_utf8mb4'completed',_utf8mb4'cancelled',_utf8mb4'rejected',_utf8mb4'expired'))))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `transaction_events`
--

LOCK TABLES `transaction_events` WRITE;
/*!40000 ALTER TABLE `transaction_events` DISABLE KEYS */;
/*!40000 ALTER TABLE `transaction_events` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `transaction_offers`
--

DROP TABLE IF EXISTS `transaction_offers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `transaction_offers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `transaction_id` int NOT NULL,
  `proposer_account_id` int NOT NULL,
  `parent_offer_id` int DEFAULT NULL,
  `amount` decimal(14,2) NOT NULL,
  `currency` varchar(3) NOT NULL DEFAULT 'INR',
  `status` varchar(20) NOT NULL DEFAULT 'pending',
  `expires_at` datetime DEFAULT NULL,
  `responded_at` datetime DEFAULT NULL,
  `active_pending_transaction_id` int GENERATED ALWAYS AS ((case when (`status` = _utf8mb4'pending') then `transaction_id` else NULL end)) STORED,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `updated_at` datetime NOT NULL DEFAULT (now()),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_transaction_offer_active_pending` (`active_pending_transaction_id`),
  KEY `fk_transaction_offer_parent` (`parent_offer_id`),
  KEY `ix_transaction_offer_transaction_created` (`transaction_id`,`created_at`),
  KEY `ix_transaction_offer_proposer_created` (`proposer_account_id`,`created_at`),
  CONSTRAINT `fk_transaction_offer_parent` FOREIGN KEY (`parent_offer_id`) REFERENCES `transaction_offers` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_transaction_offer_proposer` FOREIGN KEY (`proposer_account_id`) REFERENCES `user_accounts` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_transaction_offer_transaction` FOREIGN KEY (`transaction_id`) REFERENCES `real_estate_transactions` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `ck_transaction_offer_amount_positive` CHECK ((`amount` > 0)),
  CONSTRAINT `ck_transaction_offer_status` CHECK ((`status` in (_utf8mb4'pending',_utf8mb4'accepted',_utf8mb4'rejected',_utf8mb4'countered',_utf8mb4'withdrawn',_utf8mb4'expired')))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `transaction_offers`
--

LOCK TABLES `transaction_offers` WRITE;
/*!40000 ALTER TABLE `transaction_offers` DISABLE KEYS */;
/*!40000 ALTER TABLE `transaction_offers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_accounts`
--

DROP TABLE IF EXISTS `user_accounts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_accounts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `full_name` varchar(160) DEFAULT NULL,
  `email` varchar(254) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `role` varchar(30) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT (now()),
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_user_accounts_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_accounts`
--

LOCK TABLES `user_accounts` WRITE;
/*!40000 ALTER TABLE `user_accounts` DISABLE KEYS */;
INSERT INTO `user_accounts` VALUES (2,'Rounit Kumar',NULL,NULL,NULL,'buyer','2026-11-09 14:24:45',1),(3,'RAUNIT KUMAR','rounitmahto@gmail.com',NULL,'scrypt$3540167ee02dab91117e90f4bbdc4e0d$a7b5434a69504179f3788bcbd346820f18146ad445862a3d3f7c9384c15ea0d0441615a762fd412bd728089d5675079ac590df08e9cc8f914ef04a344551d2a0','admin','2026-11-09 18:05:31',1),(4,'Ajeet Kumar','test.123@example.com',NULL,'scrypt$9f542e96bfa110704182f1cd8c65518e$8d187d636abc8731fb3a873b6319b8133eebf2b0f80baaafebd5310955388a656e38e2fc419b35176e6e227695660caaf4b02591318b493b14128f73b6db9e55','developer','2026-11-09 21:34:43',1),(5,'RAUNIT KUMAR','rounitmahto1234@gmail.com','917970748445','scrypt$bee707558e6aea372bfc1d67d54a8ade$50076a3905e55d4ddf4b7b5cb180384937433895435432529e9f079120439638ea3bee4111b4121015b045af9ae5cf7a142c97878fc95c44f8bfc421cee999b9','buyer','2026-11-27 01:41:56',1);
/*!40000 ALTER TABLE `user_accounts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'realiq'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-29  0:10:45
