-- SQLite to MySQL Migration
-- Generated: 2026-05-15 23:30:07
-- Source: SQLite
-- Target: MySQL

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS=0;
SET SQL_MODE='NO_AUTO_VALUE_ON_ZERO';
SET TIME_ZONE='+00:00';

-- Table structure for django_migrations
DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE `django_migrations` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `app` VARCHAR(255) NOT NULL,
  `name` VARCHAR(255) NOT NULL,
  `applied` DATETIME(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: django_migrations
-- Records: 22
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (1, 'contenttypes', '0001_initial', '2026-05-15 14:30:24.002645');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (2, 'contenttypes', '0002_remove_content_type_name', '2026-05-15 14:30:24.021365');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (3, 'auth', '0001_initial', '2026-05-15 14:30:24.064378');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (4, 'auth', '0002_alter_permission_name_max_length', '2026-05-15 14:30:24.083348');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (5, 'auth', '0003_alter_user_email_max_length', '2026-05-15 14:30:24.100615');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (6, 'auth', '0004_alter_user_username_opts', '2026-05-15 14:30:24.116627');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (7, 'auth', '0005_alter_user_last_login_null', '2026-05-15 14:30:24.135826');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (8, 'auth', '0006_require_contenttypes_0002', '2026-05-15 14:30:24.150534');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (9, 'auth', '0007_alter_validators_add_error_messages', '2026-05-15 14:30:24.165810');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (10, 'auth', '0008_alter_user_username_max_length', '2026-05-15 14:30:24.180957');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (11, 'auth', '0009_alter_user_last_name_max_length', '2026-05-15 14:30:24.198471');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (12, 'auth', '0010_alter_group_name_max_length', '2026-05-15 14:30:24.217121');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (13, 'auth', '0011_update_proxy_permissions', '2026-05-15 14:30:24.233586');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (14, 'auth', '0012_alter_user_first_name_max_length', '2026-05-15 14:30:24.253356');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (15, 'users', '0001_initial', '2026-05-15 14:30:24.289213');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (16, 'admin', '0001_initial', '2026-05-15 14:30:24.322861');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (17, 'admin', '0002_logentry_remove_auto_add', '2026-05-15 14:30:24.349636');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (18, 'admin', '0003_logentry_add_action_flag_choices', '2026-05-15 14:30:24.369460');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (19, 'dataset', '0001_initial', '2026-05-15 14:30:24.388099');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (20, 'history', '0001_initial', '2026-05-15 14:30:24.403814');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (21, 'prediction', '0001_initial', '2026-05-15 14:30:24.433963');
INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES (22, 'sessions', '0001_initial', '2026-05-15 14:30:24.463318');

-- Table structure for django_content_type
DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE `django_content_type` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `app_label` VARCHAR(100) NOT NULL,
  `model` VARCHAR(100) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: django_content_type
-- Records: 10
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (1, 'admin', 'logentry');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (2, 'auth', 'permission');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (3, 'auth', 'group');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (4, 'contenttypes', 'contenttype');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (5, 'sessions', 'session');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (6, 'users', 'user');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (7, 'dataset', 'dataset');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (8, 'history', 'history');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (9, 'prediction', 'predictiontask');
INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES (10, 'prediction', 'predictionresult');

-- Table structure for auth_group_permissions
DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE `auth_group_permissions` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `group_id` INT NOT NULL,
  `permission_id` INT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: auth_group_permissions (empty)

-- Table structure for auth_permission
DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE `auth_permission` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `content_type_id` INT NOT NULL,
  `codename` VARCHAR(100) NOT NULL,
  `name` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: auth_permission
-- Records: 40
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (1, 1, 'add_logentry', 'Can add log entry');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (2, 1, 'change_logentry', 'Can change log entry');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (3, 1, 'delete_logentry', 'Can delete log entry');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (4, 1, 'view_logentry', 'Can view log entry');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (5, 2, 'add_permission', 'Can add permission');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (6, 2, 'change_permission', 'Can change permission');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (7, 2, 'delete_permission', 'Can delete permission');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (8, 2, 'view_permission', 'Can view permission');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (9, 3, 'add_group', 'Can add group');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (10, 3, 'change_group', 'Can change group');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (11, 3, 'delete_group', 'Can delete group');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (12, 3, 'view_group', 'Can view group');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (13, 4, 'add_contenttype', 'Can add content type');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (14, 4, 'change_contenttype', 'Can change content type');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (15, 4, 'delete_contenttype', 'Can delete content type');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (16, 4, 'view_contenttype', 'Can view content type');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (17, 5, 'add_session', 'Can add session');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (18, 5, 'change_session', 'Can change session');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (19, 5, 'delete_session', 'Can delete session');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (20, 5, 'view_session', 'Can view session');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (21, 6, 'add_user', 'Can add 管理员');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (22, 6, 'change_user', 'Can change 管理员');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (23, 6, 'delete_user', 'Can delete 管理员');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (24, 6, 'view_user', 'Can view 管理员');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (25, 7, 'add_dataset', 'Can add dataset');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (26, 7, 'change_dataset', 'Can change dataset');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (27, 7, 'delete_dataset', 'Can delete dataset');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (28, 7, 'view_dataset', 'Can view dataset');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (29, 8, 'add_history', 'Can add 历史记录');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (30, 8, 'change_history', 'Can change 历史记录');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (31, 8, 'delete_history', 'Can delete 历史记录');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (32, 8, 'view_history', 'Can view 历史记录');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (33, 9, 'add_predictiontask', 'Can add 预测任务');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (34, 9, 'change_predictiontask', 'Can change 预测任务');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (35, 9, 'delete_predictiontask', 'Can delete 预测任务');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (36, 9, 'view_predictiontask', 'Can view 预测任务');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (37, 10, 'add_predictionresult', 'Can add 预测结果');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (38, 10, 'change_predictionresult', 'Can change 预测结果');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (39, 10, 'delete_predictionresult', 'Can delete 预测结果');
INSERT INTO `auth_permission` (`id`, `content_type_id`, `codename`, `name`) VALUES (40, 10, 'view_predictionresult', 'Can view 预测结果');

-- Table structure for auth_group
DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE `auth_group` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(150) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: auth_group (empty)

-- Table structure for users_user
DROP TABLE IF EXISTS `users_user`;
CREATE TABLE `users_user` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `password` VARCHAR(128) NOT NULL,
  `last_login` DATE,
  `is_superuser` TEXT NOT NULL,
  `username` VARCHAR(150) NOT NULL,
  `first_name` VARCHAR(150) NOT NULL,
  `last_name` VARCHAR(150) NOT NULL,
  `email` VARCHAR(254) NOT NULL,
  `is_staff` TEXT NOT NULL,
  `is_active` TEXT NOT NULL,
  `date_joined` DATE NOT NULL,
  `role` VARCHAR(30) NOT NULL,
  `create_time` DATE NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: users_user (empty)

-- Table structure for users_user_groups
DROP TABLE IF EXISTS `users_user_groups`;
CREATE TABLE `users_user_groups` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `user_id` TEXT NOT NULL,
  `group_id` INT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: users_user_groups (empty)

-- Table structure for users_user_user_permissions
DROP TABLE IF EXISTS `users_user_user_permissions`;
CREATE TABLE `users_user_user_permissions` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `user_id` TEXT NOT NULL,
  `permission_id` INT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: users_user_user_permissions (empty)

-- Table structure for django_admin_log
DROP TABLE IF EXISTS `django_admin_log`;
CREATE TABLE `django_admin_log` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `object_id` TEXT,
  `object_repr` VARCHAR(200) NOT NULL,
  `action_flag` TEXT NOT NULL,
  `change_message` TEXT NOT NULL,
  `content_type_id` INT,
  `user_id` TEXT NOT NULL,
  `action_time` DATE NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: django_admin_log (empty)

-- Table structure for dataset
DROP TABLE IF EXISTS `dataset`;
CREATE TABLE `dataset` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `SID` VARCHAR(255),
  `NAME` VARCHAR(255),
  `ISO_TIME` DATETIME(6),
  `LAT` DOUBLE,
  `LON` DOUBLE,
  `WMO_WIND` DOUBLE,
  `WMO_PRES` DOUBLE,
  `DIST2LAND` DOUBLE,
  `STORM_SPEED` DOUBLE,
  `STORM_DIR` DOUBLE,
  `INTENSITY_CLASS` VARCHAR(255),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: dataset
-- Records: 200
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (401, '20200001N00000', 'DELLA', '2019-12-31 16:00:00', 13.06, 143.18, 15.0, 1010.0, 1207.0, 18.9, 324.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (402, '20200001N00000', 'DELLA', '2019-12-31 22:00:00', 13.99, 140.8, 15.0, 1010.0, 1037.0, 9.3, 334.1, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (403, '20200001N00000', 'DELLA', '2020-01-01 04:00:00', 14.69, 141.15, 16.9, 1008.5, 267.0, 22.2, 327.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (404, '20200001N00000', 'DELLA', '2020-01-01 10:00:00', 15.69, 139.45, 25.3, 1001.7, 1474.0, 5.8, 302.3, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (405, '20200001N00000', 'DELLA', '2020-01-01 16:00:00', 16.09, 135.67, 33.8, 995.0, 1385.0, 19.3, 337.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (406, '20200001N00000', 'DELLA', '2020-01-01 22:00:00', 17.59, 130.76, 42.2, 988.2, 1956.0, 23.6, 303.7, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (407, '20200001N00000', 'DELLA', '2020-01-02 04:00:00', 20.68, 130.2, 50.6, 981.5, 1546.0, 20.9, 335.9, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (408, '20200001N00000', 'DELLA', '2020-01-02 10:00:00', 21.82, 133.76, 59.1, 974.7, 570.0, 17.5, 323.6, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (409, '20200001N00000', 'DELLA', '2020-01-02 16:00:00', 19.65, 131.8, 67.5, 968.0, 1063.0, 22.6, 312.1, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (410, '20200001N00000', 'DELLA', '2020-01-02 22:00:00', 23.43, 129.69, 76.0, 961.2, 1933.0, 5.9, 310.3, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (411, '20200001N00000', 'DELLA', '2020-01-03 04:00:00', 22.1, 128.63, 84.4, 954.5, 1892.0, 24.2, 338.0, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (412, '20200001N00000', 'DELLA', '2020-01-03 10:00:00', 22.15, 126.78, 92.8, 947.7, 1364.0, 23.5, 299.9, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (413, '20200001N00000', 'DELLA', '2020-01-03 16:00:00', 25.21, 118.81, 101.3, 941.0, 1799.0, 10.8, 322.8, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (414, '20200001N00000', 'DELLA', '2020-01-03 22:00:00', 28.55, 124.53, 88.6, 951.1, 667.0, 22.3, 312.3, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (415, '20200001N00000', 'DELLA', '2020-01-04 04:00:00', 29.86, 120.01, 76.0, 961.2, 61.0, 19.0, 314.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (416, '20200001N00000', 'DELLA', '2020-01-04 10:00:00', 33.9, 107.06, 63.3, 971.4, 1180.0, 10.8, 309.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (417, '20200001N00000', 'DELLA', '2020-01-04 16:00:00', 27.33, 119.78, 50.6, 981.5, 982.0, 10.1, 331.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (418, '20200001N00000', 'DELLA', '2020-01-04 22:00:00', 28.35, 104.54, 38.0, 991.6, 1175.0, 10.7, 336.4, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (419, '20200001N00000', 'DELLA', '2020-01-05 04:00:00', 27.7, 120.37, 25.3, 1001.7, 759.0, 14.4, 327.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (420, '20200001N00000', 'DELLA', '2020-01-05 10:00:00', 36.6, 120.16, 15.0, 1010.0, 36.0, 15.2, 307.6, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (421, '20200002N00000', 'BESS', '2020-01-31 16:00:00', 12.95, 144.77, 15.0, 1010.0, 342.0, 16.2, 291.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (422, '20200002N00000', 'BESS', '2020-01-31 22:00:00', 13.79, 142.97, 15.0, 1010.0, 855.0, 18.6, 307.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (423, '20200002N00000', 'BESS', '2020-02-01 04:00:00', 14.91, 140.63, 15.0, 1010.0, 1535.0, 18.7, 291.2, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (424, '20200002N00000', 'BESS', '2020-02-01 10:00:00', 16.18, 140.81, 19.3, 1006.6, 1764.0, 12.5, 305.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (425, '20200002N00000', 'BESS', '2020-02-01 16:00:00', 16.84, 136.14, 25.7, 1001.4, 18.0, 21.8, 295.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (426, '20200002N00000', 'BESS', '2020-02-01 22:00:00', 19.6, 136.94, 32.1, 996.3, 278.0, 9.4, 307.6, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (427, '20200002N00000', 'BESS', '2020-02-02 04:00:00', 21.04, 138.6, 38.6, 991.2, 462.0, 18.4, 298.7, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (428, '20200002N00000', 'BESS', '2020-02-02 10:00:00', 18.46, 136.66, 45.0, 986.0, 836.0, 13.2, 294.1, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (429, '20200002N00000', 'BESS', '2020-02-02 16:00:00', 24.41, 129.42, 51.4, 980.9, 1288.0, 14.9, 292.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (430, '20200002N00000', 'BESS', '2020-02-02 22:00:00', 22.52, 127.51, 57.8, 975.7, 1904.0, 21.4, 281.7, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (431, '20200002N00000', 'BESS', '2020-02-03 04:00:00', 21.35, 122.37, 64.3, 970.6, 1178.0, 24.2, 289.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (432, '20200002N00000', 'BESS', '2020-02-03 10:00:00', 21.4, 121.69, 70.7, 965.4, 849.0, 6.8, 298.0, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (433, '20200002N00000', 'BESS', '2020-02-03 16:00:00', 24.02, 126.53, 77.1, 960.3, 986.0, 15.8, 291.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (434, '20200002N00000', 'BESS', '2020-02-03 22:00:00', 24.77, 113.51, 67.5, 968.0, 977.0, 21.9, 310.7, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (435, '20200002N00000', 'BESS', '2020-02-04 04:00:00', 24.03, 113.64, 57.8, 975.7, 950.0, 12.8, 299.7, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (436, '20200002N00000', 'BESS', '2020-02-04 10:00:00', 25.46, 120.59, 48.2, 983.4, 494.0, 14.4, 316.0, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (437, '20200002N00000', 'BESS', '2020-02-04 16:00:00', 28.66, 128.02, 38.6, 991.2, 1286.0, 17.4, 313.6, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (438, '20200002N00000', 'BESS', '2020-02-04 22:00:00', 28.56, 121.09, 28.9, 998.9, 954.0, 13.8, 309.3, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (439, '20200002N00000', 'BESS', '2020-02-05 04:00:00', 27.08, 124.97, 19.3, 1006.6, 1721.0, 18.2, 301.0, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (440, '20200002N00000', 'BESS', '2020-02-05 10:00:00', 37.52, 103.97, 15.0, 1010.0, 1771.0, 22.9, 309.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (441, '20200003N00000', 'CARLA', '2020-02-29 16:00:00', 11.93, 143.67, 15.0, 1010.0, 1846.0, 20.0, 315.0, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (442, '20200003N00000', 'CARLA', '2020-02-29 22:00:00', 12.95, 142.48, 15.0, 1010.0, 478.0, 20.1, 308.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (443, '20200003N00000', 'CARLA', '2020-03-01 04:00:00', 14.8, 140.12, 20.0, 1006.0, 115.0, 20.0, 306.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (444, '20200003N00000', 'CARLA', '2020-03-01 10:00:00', 14.65, 137.91, 30.0, 998.0, 58.0, 22.5, 340.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (445, '20200003N00000', 'CARLA', '2020-03-01 16:00:00', 17.07, 138.56, 40.0, 990.0, 183.0, 5.6, 312.0, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (446, '20200003N00000', 'CARLA', '2020-03-01 22:00:00', 19.24, 138.48, 50.0, 982.0, 1699.0, 23.1, 302.4, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (447, '20200003N00000', 'CARLA', '2020-03-02 04:00:00', 20.75, 133.64, 60.0, 974.0, 1488.0, 13.3, 330.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (448, '20200003N00000', 'CARLA', '2020-03-02 10:00:00', 17.85, 131.39, 70.0, 966.0, 645.0, 7.1, 308.5, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (449, '20200003N00000', 'CARLA', '2020-03-02 16:00:00', 20.25, 132.15, 80.0, 958.0, 1858.0, 12.0, 302.8, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (450, '20200003N00000', 'CARLA', '2020-03-02 22:00:00', 20.0, 131.22, 90.0, 950.0, 912.0, 5.7, 331.7, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (451, '20200003N00000', 'CARLA', '2020-03-03 04:00:00', 25.76, 123.58, 100.0, 942.0, 1723.0, 22.4, 312.7, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (452, '20200003N00000', 'CARLA', '2020-03-03 10:00:00', 23.72, 123.98, 110.0, 934.0, 1791.0, 9.3, 302.9, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (453, '20200003N00000', 'CARLA', '2020-03-03 16:00:00', 23.94, 115.85, 120.0, 926.0, 926.0, 13.2, 305.3, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (454, '20200003N00000', 'CARLA', '2020-03-03 22:00:00', 28.7, 115.76, 105.0, 938.0, 1908.0, 24.3, 311.3, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (455, '20200003N00000', 'CARLA', '2020-03-04 04:00:00', 23.98, 118.72, 90.0, 950.0, 1829.0, 7.6, 338.2, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (456, '20200003N00000', 'CARLA', '2020-03-04 10:00:00', 30.83, 124.51, 75.0, 962.0, 1426.0, 9.4, 332.3, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (457, '20200003N00000', 'CARLA', '2020-03-04 16:00:00', 35.86, 121.44, 60.0, 974.0, 1243.0, 14.5, 327.9, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (458, '20200003N00000', 'CARLA', '2020-03-04 22:00:00', 29.38, 102.27, 45.0, 986.0, 1798.0, 22.1, 304.5, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (459, '20200003N00000', 'CARLA', '2020-03-05 04:00:00', 29.3, 113.51, 30.0, 998.0, 1451.0, 16.6, 305.0, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (460, '20200003N00000', 'CARLA', '2020-03-05 10:00:00', 28.68, 104.72, 15.0, 1010.0, 1285.0, 23.9, 337.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (461, '20200004N00000', 'DINAH', '2020-03-31 16:00:00', 15.37, 155.19, 15.0, 1010.0, 1417.0, 6.0, 274.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (462, '20200004N00000', 'DINAH', '2020-03-31 22:00:00', 16.46, 153.0, 15.0, 1010.0, 725.0, 5.4, 276.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (463, '20200004N00000', 'DINAH', '2020-04-01 04:00:00', 17.59, 151.07, 15.7, 1009.4, 717.0, 10.4, 290.3, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (464, '20200004N00000', 'DINAH', '2020-04-01 10:00:00', 18.2, 149.11, 23.6, 1003.1, 1287.0, 6.0, 303.1, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (465, '20200004N00000', 'DINAH', '2020-04-01 16:00:00', 18.57, 150.78, 31.5, 996.8, 687.0, 11.8, 293.0, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (466, '20200004N00000', 'DINAH', '2020-04-01 22:00:00', 21.35, 148.06, 39.3, 990.5, 348.0, 15.7, 283.9, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (467, '20200004N00000', 'DINAH', '2020-04-02 04:00:00', 20.73, 148.43, 47.2, 984.2, 424.0, 18.5, 284.6, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (468, '20200004N00000', 'DINAH', '2020-04-02 10:00:00', 24.17, 140.77, 55.1, 977.9, 77.0, 24.9, 285.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (469, '20200004N00000', 'DINAH', '2020-04-02 16:00:00', 24.42, 145.66, 62.9, 971.7, 1470.0, 22.0, 300.3, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (470, '20200004N00000', 'DINAH', '2020-04-02 22:00:00', 24.62, 139.31, 70.8, 965.4, 1628.0, 9.8, 266.6, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (471, '20200004N00000', 'DINAH', '2020-04-03 04:00:00', 26.82, 144.72, 78.7, 959.1, 1399.0, 17.0, 276.8, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (472, '20200004N00000', 'DINAH', '2020-04-03 10:00:00', 26.77, 137.06, 86.5, 952.8, 895.0, 21.7, 272.9, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (473, '20200004N00000', 'DINAH', '2020-04-03 16:00:00', 27.24, 141.51, 94.4, 946.5, 504.0, 17.1, 294.3, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (474, '20200004N00000', 'DINAH', '2020-04-03 22:00:00', 33.67, 126.15, 82.6, 955.9, 156.0, 6.5, 270.7, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (475, '20200004N00000', 'DINAH', '2020-04-04 04:00:00', 26.02, 133.64, 70.8, 965.4, 1939.0, 14.5, 267.7, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (476, '20200004N00000', 'DINAH', '2020-04-04 10:00:00', 37.68, 126.97, 59.0, 974.8, 1852.0, 13.1, 301.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (477, '20200004N00000', 'DINAH', '2020-04-04 16:00:00', 28.69, 121.86, 47.2, 984.2, 1559.0, 14.7, 276.6, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (478, '20200004N00000', 'DINAH', '2020-04-04 22:00:00', 36.24, 117.14, 35.4, 993.7, 489.0, 7.2, 267.3, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (479, '20200004N00000', 'DINAH', '2020-04-05 04:00:00', 38.91, 128.16, 23.6, 1003.1, 332.0, 16.2, 281.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (480, '20200004N00000', 'DINAH', '2020-04-05 10:00:00', 30.79, 134.5, 15.0, 1010.0, 175.0, 24.7, 284.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (481, '20200005N00000', 'EMMA', '2020-04-30 16:00:00', 15.81, 150.89, 15.0, 1010.0, 73.0, 20.6, 342.6, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (482, '20200005N00000', 'EMMA', '2020-04-30 22:00:00', 17.19, 149.19, 15.0, 1010.0, 1432.0, 19.9, 344.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (483, '20200005N00000', 'EMMA', '2020-05-01 04:00:00', 18.26, 148.84, 24.2, 1002.6, 444.0, 23.9, 348.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (484, '20200005N00000', 'EMMA', '2020-05-01 10:00:00', 19.44, 145.17, 36.3, 992.9, 443.0, 13.8, 323.8, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (485, '20200005N00000', 'EMMA', '2020-05-01 16:00:00', 20.96, 140.94, 48.4, 983.2, 225.0, 7.1, 331.0, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (486, '20200005N00000', 'EMMA', '2020-05-01 22:00:00', 22.45, 139.96, 60.6, 973.6, 864.0, 6.0, 320.3, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (487, '20200005N00000', 'EMMA', '2020-05-02 04:00:00', 24.49, 142.23, 72.7, 963.9, 1489.0, 20.7, 313.0, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (488, '20200005N00000', 'EMMA', '2020-05-02 10:00:00', 24.67, 134.57, 84.8, 954.2, 1234.0, 8.7, 338.7, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (489, '20200005N00000', 'EMMA', '2020-05-02 16:00:00', 23.17, 133.0, 96.9, 944.5, 396.0, 18.2, 309.9, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (490, '20200005N00000', 'EMMA', '2020-05-02 22:00:00', 26.73, 134.97, 109.0, 934.8, 1980.0, 25.0, 310.1, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (491, '20200005N00000', 'EMMA', '2020-05-03 04:00:00', 26.73, 139.63, 121.1, 925.1, 319.0, 22.3, 309.3, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (492, '20200005N00000', 'EMMA', '2020-05-03 10:00:00', 25.78, 132.02, 133.2, 915.4, 1896.0, 17.7, 344.3, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (493, '20200005N00000', 'EMMA', '2020-05-03 16:00:00', 32.92, 127.74, 145.3, 905.7, 490.0, 15.4, 324.4, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (494, '20200005N00000', 'EMMA', '2020-05-03 22:00:00', 28.79, 126.78, 127.2, 920.3, 1681.0, 10.5, 344.3, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (495, '20200005N00000', 'EMMA', '2020-05-04 04:00:00', 36.7, 134.9, 109.0, 934.8, 533.0, 22.1, 312.2, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (496, '20200005N00000', 'EMMA', '2020-05-04 10:00:00', 36.07, 116.47, 90.8, 949.3, 516.0, 16.8, 321.8, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (497, '20200005N00000', 'EMMA', '2020-05-04 16:00:00', 32.3, 117.41, 72.7, 963.9, 522.0, 19.0, 317.6, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (498, '20200005N00000', 'EMMA', '2020-05-04 22:00:00', 35.9, 123.38, 54.5, 978.4, 1476.0, 18.0, 323.8, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (499, '20200005N00000', 'EMMA', '2020-05-05 04:00:00', 35.11, 113.75, 36.3, 992.9, 1372.0, 5.3, 325.2, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (500, '20200005N00000', 'EMMA', '2020-05-05 10:00:00', 43.47, 128.66, 18.2, 1007.5, 798.0, 21.2, 333.3, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (501, '20200006N00000', 'FREDA', '2020-05-31 16:00:00', 13.23, 151.16, 15.0, 1010.0, 265.0, 22.4, 319.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (502, '20200006N00000', 'FREDA', '2020-05-31 22:00:00', 14.37, 150.04, 15.0, 1010.0, 1172.0, 18.2, 334.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (503, '20200006N00000', 'FREDA', '2020-06-01 04:00:00', 15.95, 146.31, 17.5, 1008.0, 1608.0, 5.5, 327.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (504, '20200006N00000', 'FREDA', '2020-06-01 10:00:00', 16.76, 145.47, 26.3, 1001.0, 2.0, 23.8, 339.3, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (505, '20200006N00000', 'FREDA', '2020-06-01 16:00:00', 18.1, 146.69, 35.1, 993.9, 1055.0, 19.8, 316.5, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (506, '20200006N00000', 'FREDA', '2020-06-01 22:00:00', 20.51, 139.25, 43.8, 986.9, 359.0, 17.5, 322.1, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (507, '20200006N00000', 'FREDA', '2020-06-02 04:00:00', 21.42, 144.56, 52.6, 979.9, 849.0, 23.6, 345.8, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (508, '20200006N00000', 'FREDA', '2020-06-02 10:00:00', 21.31, 139.91, 61.4, 972.9, 1020.0, 12.8, 320.8, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (509, '20200006N00000', 'FREDA', '2020-06-02 16:00:00', 20.45, 134.95, 70.1, 965.9, 793.0, 15.4, 343.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (510, '20200006N00000', 'FREDA', '2020-06-02 22:00:00', 21.55, 135.88, 78.9, 958.9, 259.0, 19.7, 312.6, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (511, '20200006N00000', 'FREDA', '2020-06-03 04:00:00', 22.57, 139.71, 87.7, 951.9, 1742.0, 12.5, 345.1, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (512, '20200006N00000', 'FREDA', '2020-06-03 10:00:00', 25.9, 137.15, 96.4, 944.8, 180.0, 14.4, 345.6, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (513, '20200006N00000', 'FREDA', '2020-06-03 16:00:00', 26.95, 122.28, 105.2, 937.8, 1287.0, 14.9, 322.1, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (514, '20200006N00000', 'FREDA', '2020-06-03 22:00:00', 27.66, 130.75, 92.1, 948.4, 1337.0, 12.4, 331.8, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (515, '20200006N00000', 'FREDA', '2020-06-04 04:00:00', 26.2, 117.48, 78.9, 958.9, 1853.0, 19.6, 323.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (516, '20200006N00000', 'FREDA', '2020-06-04 10:00:00', 32.2, 119.85, 65.8, 969.4, 495.0, 21.0, 343.5, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (517, '20200006N00000', 'FREDA', '2020-06-04 16:00:00', 33.09, 111.92, 52.6, 979.9, 833.0, 9.2, 317.9, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (518, '20200006N00000', 'FREDA', '2020-06-04 22:00:00', 30.9, 114.83, 39.5, 990.4, 821.0, 11.4, 347.3, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (519, '20200006N00000', 'FREDA', '2020-06-05 04:00:00', 28.94, 115.83, 26.3, 1001.0, 779.0, 9.7, 317.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (520, '20200006N00000', 'FREDA', '2020-06-05 10:00:00', 37.7, 112.69, 15.0, 1010.0, 579.0, 5.9, 312.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (521, '20200007N00000', 'GEORGIA', '2020-06-30 16:00:00', 13.86, 146.66, 15.0, 1010.0, 1326.0, 5.7, 2.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (522, '20200007N00000', 'GEORGIA', '2020-06-30 22:00:00', 15.02, 145.1, 15.0, 1010.0, 1196.0, 19.9, 350.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (523, '20200007N00000', 'GEORGIA', '2020-07-01 04:00:00', 15.75, 142.65, 15.0, 1010.0, 135.0, 24.8, 12.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (524, '20200007N00000', 'GEORGIA', '2020-07-01 10:00:00', 17.44, 139.22, 18.1, 1007.5, 152.0, 20.4, 339.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (525, '20200007N00000', 'GEORGIA', '2020-07-01 16:00:00', 19.03, 138.1, 24.2, 1002.7, 899.0, 9.2, 352.2, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (526, '20200007N00000', 'GEORGIA', '2020-07-01 22:00:00', 18.6, 134.3, 30.2, 997.8, 843.0, 9.0, 12.6, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (527, '20200007N00000', 'GEORGIA', '2020-07-02 04:00:00', 22.58, 138.08, 36.2, 993.0, 1898.0, 20.0, 353.0, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (528, '20200007N00000', 'GEORGIA', '2020-07-02 10:00:00', 21.53, 131.44, 42.3, 988.2, 47.0, 9.1, 9.8, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (529, '20200007N00000', 'GEORGIA', '2020-07-02 16:00:00', 23.53, 131.55, 48.3, 983.3, 1722.0, 19.6, 2.8, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (530, '20200007N00000', 'GEORGIA', '2020-07-02 22:00:00', 25.67, 136.31, 54.4, 978.5, 196.0, 19.5, 10.0, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (531, '20200007N00000', 'GEORGIA', '2020-07-03 04:00:00', 23.52, 130.33, 60.4, 973.7, 326.0, 12.2, 9.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (532, '20200007N00000', 'GEORGIA', '2020-07-03 10:00:00', 23.2, 128.89, 66.4, 968.8, 1109.0, 12.8, 347.0, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (533, '20200007N00000', 'GEORGIA', '2020-07-03 16:00:00', 24.73, 130.21, 72.5, 964.0, 889.0, 12.8, 353.3, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (534, '20200007N00000', 'GEORGIA', '2020-07-03 22:00:00', 24.24, 127.33, 63.4, 971.3, 675.0, 22.3, 348.7, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (535, '20200007N00000', 'GEORGIA', '2020-07-04 04:00:00', 32.88, 120.89, 54.4, 978.5, 249.0, 5.3, 355.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (536, '20200007N00000', 'GEORGIA', '2020-07-04 10:00:00', 28.6, 117.9, 45.3, 985.8, 389.0, 20.8, 6.0, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (537, '20200007N00000', 'GEORGIA', '2020-07-04 16:00:00', 34.04, 119.94, 36.2, 993.0, 273.0, 16.9, 344.7, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (538, '20200007N00000', 'GEORGIA', '2020-07-04 22:00:00', 31.85, 105.3, 27.2, 1000.3, 1533.0, 11.6, 342.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (539, '20200007N00000', 'GEORGIA', '2020-07-05 04:00:00', 32.85, 126.67, 18.1, 1007.5, 1602.0, 11.0, 348.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (540, '20200007N00000', 'GEORGIA', '2020-07-05 10:00:00', 37.17, 115.45, 15.0, 1010.0, 1496.0, 14.8, 7.6, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (541, '20200008N00000', 'HARRIET', '2020-07-31 16:00:00', 18.59, 157.2, 15.0, 1010.0, 158.0, 11.0, 308.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (542, '20200008N00000', 'HARRIET', '2020-07-31 22:00:00', 19.95, 155.76, 15.0, 1010.0, 1758.0, 11.5, 297.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (543, '20200008N00000', 'HARRIET', '2020-08-01 04:00:00', 20.95, 154.48, 15.0, 1010.0, 1946.0, 20.0, 324.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (544, '20200008N00000', 'HARRIET', '2020-08-01 10:00:00', 22.6, 149.94, 19.3, 1006.5, 1505.0, 19.7, 290.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (545, '20200008N00000', 'HARRIET', '2020-08-01 16:00:00', 23.93, 150.87, 25.8, 1001.4, 1653.0, 5.2, 297.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (546, '20200008N00000', 'HARRIET', '2020-08-01 22:00:00', 24.57, 148.1, 32.2, 996.2, 1600.0, 5.7, 305.9, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (547, '20200008N00000', 'HARRIET', '2020-08-02 04:00:00', 25.6, 143.91, 38.7, 991.1, 1351.0, 21.9, 291.7, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (548, '20200008N00000', 'HARRIET', '2020-08-02 10:00:00', 25.87, 140.78, 45.1, 985.9, 853.0, 9.6, 294.0, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (549, '20200008N00000', 'HARRIET', '2020-08-02 16:00:00', 30.04, 146.75, 51.6, 980.7, 1542.0, 22.4, 308.6, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (550, '20200008N00000', 'HARRIET', '2020-08-02 22:00:00', 31.1, 135.71, 58.0, 975.6, 1524.0, 23.8, 305.0, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (551, '20200008N00000', 'HARRIET', '2020-08-03 04:00:00', 28.26, 146.53, 64.5, 970.4, 830.0, 22.6, 309.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (552, '20200008N00000', 'HARRIET', '2020-08-03 10:00:00', 29.55, 130.68, 70.9, 965.3, 1218.0, 24.4, 316.3, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (553, '20200008N00000', 'HARRIET', '2020-08-03 16:00:00', 33.71, 142.18, 77.4, 960.1, 1122.0, 11.4, 298.8, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (554, '20200008N00000', 'HARRIET', '2020-08-03 22:00:00', 37.3, 126.46, 67.7, 967.9, 792.0, 10.4, 290.9, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (555, '20200008N00000', 'HARRIET', '2020-08-04 04:00:00', 32.24, 124.9, 58.0, 975.6, 1398.0, 11.2, 309.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (556, '20200008N00000', 'HARRIET', '2020-08-04 10:00:00', 37.12, 133.45, 48.3, 983.3, 1598.0, 13.7, 315.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (557, '20200008N00000', 'HARRIET', '2020-08-04 16:00:00', 37.49, 119.63, 38.7, 991.1, 568.0, 9.5, 328.6, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (558, '20200008N00000', 'HARRIET', '2020-08-04 22:00:00', 35.01, 134.51, 29.0, 998.8, 1038.0, 18.1, 323.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (559, '20200008N00000', 'HARRIET', '2020-08-05 04:00:00', 33.39, 133.15, 19.3, 1006.5, 845.0, 16.3, 321.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (560, '20200008N00000', 'HARRIET', '2020-08-05 10:00:00', 46.58, 127.82, 15.0, 1010.0, 163.0, 13.6, 322.1, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (561, '20200009N00000', 'IVY', '2020-08-31 16:00:00', 19.63, 148.59, 15.0, 1010.0, 656.0, 24.5, 300.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (562, '20200009N00000', 'IVY', '2020-08-31 22:00:00', 20.79, 147.14, 15.0, 1010.0, 1595.0, 15.4, 313.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (563, '20200009N00000', 'IVY', '2020-09-01 04:00:00', 22.61, 144.67, 24.0, 1002.8, 740.0, 23.3, 278.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (564, '20200009N00000', 'IVY', '2020-09-01 10:00:00', 24.07, 142.2, 36.0, 993.2, 1947.0, 17.1, 314.0, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (565, '20200009N00000', 'IVY', '2020-09-01 16:00:00', 23.31, 141.75, 48.0, 983.6, 657.0, 17.4, 280.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (566, '20200009N00000', 'IVY', '2020-09-01 22:00:00', 24.9, 141.92, 60.0, 974.0, 484.0, 19.5, 289.1, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (567, '20200009N00000', 'IVY', '2020-09-02 04:00:00', 28.4, 136.31, 72.0, 964.4, 1964.0, 14.5, 313.6, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (568, '20200009N00000', 'IVY', '2020-09-02 10:00:00', 28.08, 139.57, 84.0, 954.8, 618.0, 23.2, 283.1, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (569, '20200009N00000', 'IVY', '2020-09-02 16:00:00', 31.1, 128.72, 96.1, 945.2, 606.0, 12.1, 285.8, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (570, '20200009N00000', 'IVY', '2020-09-02 22:00:00', 29.14, 136.07, 108.1, 935.5, 789.0, 23.8, 297.1, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (571, '20200009N00000', 'IVY', '2020-09-03 04:00:00', 30.27, 132.49, 120.1, 925.9, 718.0, 18.5, 277.8, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (572, '20200009N00000', 'IVY', '2020-09-03 10:00:00', 32.67, 134.34, 132.1, 916.3, 734.0, 10.8, 300.4, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (573, '20200009N00000', 'IVY', '2020-09-03 16:00:00', 31.77, 136.55, 144.1, 906.7, 53.0, 7.5, 285.1, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (574, '20200009N00000', 'IVY', '2020-09-03 22:00:00', 35.99, 130.35, 126.1, 921.1, 1904.0, 5.5, 292.7, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (575, '20200009N00000', 'IVY', '2020-09-04 04:00:00', 39.9, 113.82, 108.1, 935.5, 1070.0, 6.9, 303.6, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (576, '20200009N00000', 'IVY', '2020-09-04 10:00:00', 39.14, 130.67, 90.1, 950.0, 675.0, 5.4, 300.4, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (577, '20200009N00000', 'IVY', '2020-09-04 16:00:00', 41.0, 108.64, 72.0, 964.4, 450.0, 9.3, 313.5, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (578, '20200009N00000', 'IVY', '2020-09-04 22:00:00', 44.55, 126.3, 54.0, 978.8, 146.0, 15.9, 312.7, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (579, '20200009N00000', 'IVY', '2020-09-05 04:00:00', 35.8, 128.21, 36.0, 993.2, 1045.0, 7.2, 280.9, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (580, '20200009N00000', 'IVY', '2020-09-05 10:00:00', 43.84, 117.94, 18.0, 1007.6, 502.0, 8.0, 309.7, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (581, '20200010N00000', 'JEAN', '2020-09-30 16:00:00', 12.31, 142.02, 15.0, 1010.0, 1020.0, 16.5, 294.1, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (582, '20200010N00000', 'JEAN', '2020-09-30 22:00:00', 13.51, 139.99, 15.0, 1010.0, 1535.0, 9.3, 266.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (583, '20200010N00000', 'JEAN', '2020-10-01 04:00:00', 14.22, 138.44, 21.9, 1004.5, 1653.0, 8.3, 271.4, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (584, '20200010N00000', 'JEAN', '2020-10-01 10:00:00', 16.1, 136.16, 32.8, 995.7, 1963.0, 10.4, 267.5, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (585, '20200010N00000', 'JEAN', '2020-10-01 16:00:00', 16.63, 137.24, 43.8, 987.0, 718.0, 5.9, 273.8, '热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (586, '20200010N00000', 'JEAN', '2020-10-01 22:00:00', 16.39, 136.66, 54.7, 978.2, 1880.0, 24.3, 281.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (587, '20200010N00000', 'JEAN', '2020-10-02 04:00:00', 17.93, 132.14, 65.6, 969.5, 666.0, 24.3, 272.2, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (588, '20200010N00000', 'JEAN', '2020-10-02 10:00:00', 19.49, 134.33, 76.6, 960.7, 7.0, 19.4, 285.0, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (589, '20200010N00000', 'JEAN', '2020-10-02 16:00:00', 21.14, 131.8, 87.5, 952.0, 995.0, 14.5, 290.9, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (590, '20200010N00000', 'JEAN', '2020-10-02 22:00:00', 19.49, 126.42, 98.4, 943.2, 207.0, 9.8, 290.6, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (591, '20200010N00000', 'JEAN', '2020-10-03 04:00:00', 26.58, 117.46, 109.4, 934.5, 95.0, 9.0, 286.2, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (592, '20200010N00000', 'JEAN', '2020-10-03 10:00:00', 28.04, 129.72, 120.3, 925.7, 1304.0, 11.3, 293.6, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (593, '20200010N00000', 'JEAN', '2020-10-03 16:00:00', 24.2, 117.71, 131.3, 917.0, 1480.0, 5.9, 286.7, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (594, '20200010N00000', 'JEAN', '2020-10-03 22:00:00', 22.52, 116.11, 114.9, 930.1, 1092.0, 5.6, 271.9, '超强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (595, '20200010N00000', 'JEAN', '2020-10-04 04:00:00', 23.5, 122.08, 98.4, 943.2, 1658.0, 7.8, 266.6, '强台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (596, '20200010N00000', 'JEAN', '2020-10-04 10:00:00', 29.16, 124.45, 82.0, 956.4, 868.0, 19.8, 276.1, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (597, '20200010N00000', 'JEAN', '2020-10-04 16:00:00', 33.09, 119.72, 65.6, 969.5, 116.0, 15.2, 264.9, '台风');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (598, '20200010N00000', 'JEAN', '2020-10-04 22:00:00', 28.2, 100.77, 49.2, 982.6, 231.0, 19.4, 285.5, '强热带风暴');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (599, '20200010N00000', 'JEAN', '2020-10-05 04:00:00', 26.57, 109.76, 32.8, 995.7, 1913.0, 24.7, 283.8, '热带低压');
INSERT INTO `dataset` (`id`, `SID`, `NAME`, `ISO_TIME`, `LAT`, `LON`, `WMO_WIND`, `WMO_PRES`, `DIST2LAND`, `STORM_SPEED`, `STORM_DIR`, `INTENSITY_CLASS`) VALUES (600, '20200010N00000', 'JEAN', '2020-10-05 10:00:00', 29.23, 110.75, 16.4, 1008.9, 137.0, 15.7, 292.8, '热带低压');

-- Table structure for history_history
DROP TABLE IF EXISTS `history_history`;
CREATE TABLE `history_history` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `input` TEXT NOT NULL,
  `result` TEXT NOT NULL,
  `image` VARCHAR(100),
  `video` VARCHAR(100),
  `comment` TEXT,
  `datatime` DATE NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: history_history (empty)

-- Table structure for prediction_predictiontask
DROP TABLE IF EXISTS `prediction_predictiontask`;
CREATE TABLE `prediction_predictiontask` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `typhoon_id` VARCHAR(50) NOT NULL,
  `typhoon_name` VARCHAR(100) NOT NULL,
  `created_at` DATE NOT NULL,
  `status` VARCHAR(20) NOT NULL,
  `model_name` VARCHAR(50) NOT NULL,
  `comment` TEXT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: prediction_predictiontask (empty)

-- Table structure for prediction_predictionresult
DROP TABLE IF EXISTS `prediction_predictionresult`;
CREATE TABLE `prediction_predictionresult` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `forecast_hour` INT NOT NULL,
  `lat` DOUBLE NOT NULL,
  `lon` DOUBLE NOT NULL,
  `wind_speed` DOUBLE,
  `pressure` DOUBLE,
  `intensity_class` VARCHAR(20) NOT NULL,
  `is_actual` TEXT NOT NULL,
  `task_id` TEXT NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: prediction_predictionresult (empty)

-- Table structure for django_session
DROP TABLE IF EXISTS `django_session`;
CREATE TABLE `django_session` (
  `session_key` VARCHAR(40) NOT NULL,
  `session_data` TEXT NOT NULL,
  `expire_date` DATE NOT NULL,
  PRIMARY KEY (`session_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: django_session (empty)

-- Table structure for prediction_results
DROP TABLE IF EXISTS `prediction_results`;
CREATE TABLE `prediction_results` (
  `id` INT AUTO_INCREMENT,
  `typhoon_id` VARCHAR(50),
  `pred_lat` TEXT,
  `pred_lon` TEXT,
  `pred_wmo_wind` TEXT,
  `pred_wmo_pres` TEXT,
  `true_lat` TEXT,
  `true_lon` TEXT,
  `true_wmo_wind` TEXT,
  `true_wmo_pres` TEXT,
  `error_lat` TEXT,
  `error_lon` TEXT,
  `error_wmo_wind` TEXT,
  `error_wmo_pres` TEXT,
  `created_at` DATETIME(6),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table: prediction_results
-- Records: 45
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (1, '20200005N00000', 21.941992, 140.95499, 41.94616, 988.9561, 22.45, 139.96, 60.6, 973.6, -0.50800896, 0.99497986, -18.65384, 15.35614, '2026-05-15 23:00:35.197949');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (2, '20200005N00000', 23.224052, 140.21808, 55.073257, 977.7663, 24.49, 142.23, 72.7, 963.9, -1.2659473, -2.011917, -17.62674, 13.866272, '2026-05-15 23:00:35.209919');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (3, '20200005N00000', 24.134323, 136.8498, 75.21131, 961.737, 24.67, 134.57, 84.8, 954.2, -0.53567696, 2.2797852, -9.588692, 7.5369873, '2026-05-15 23:00:35.220817');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (4, '20200005N00000', 26.10891, 134.1063, 85.84378, 952.7413, 23.17, 133.0, 96.9, 944.5, 2.9389095, 1.1062927, -11.056221, 8.241272, '2026-05-15 23:00:35.232555');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (5, '20200005N00000', 27.410246, 130.24042, 92.99303, 947.5722, 26.73, 134.97, 109.0, 934.8, 0.68024635, -4.7295837, -16.006973, 12.772217, '2026-05-15 23:00:35.245012');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (6, '20200005N00000', 28.373592, 127.48718, 100.401085, 941.8125, 26.73, 139.63, 121.1, 925.1, 1.6435928, -12.142822, -20.698914, 16.712524, '2026-05-15 23:00:35.256625');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (7, '20200005N00000', 29.385223, 124.09171, 103.64656, 940.0492, 25.78, 132.02, 133.2, 915.4, 3.6052227, -7.9282913, -29.553436, 24.64917, '2026-05-15 23:00:35.268665');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (8, '20200005N00000', 28.951557, 123.02425, 108.935745, 934.92706, 32.92, 127.74, 145.3, 905.7, -3.968441, -4.7157516, -36.364258, 29.22705, '2026-05-15 23:00:35.282212');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (9, '20200005N00000', 29.985409, 120.208534, 110.12153, 935.1858, 28.79, 126.78, 127.2, 920.3, 1.1954079, -6.5714645, -17.078468, 14.885803, '2026-05-15 23:00:35.296388');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (10, '20200005N00000', 30.831959, 119.78803, 96.340645, 946.46484, 36.7, 134.9, 109.0, 934.8, -5.868042, -15.111961, -12.659355, 11.664856, '2026-05-15 23:00:35.308319');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (11, '20200005N00000', 31.976128, 116.169846, 85.435616, 956.3452, 36.07, 116.47, 90.8, 949.3, -4.093872, -0.30015564, -5.3643875, 7.045227, '2026-05-15 23:00:35.321242');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (12, '20200005N00000', 32.040726, 113.23017, 57.19568, 978.00665, 32.3, 117.41, 72.7, 963.9, -0.25927353, -4.1798325, -15.504318, 14.106628, '2026-05-15 23:00:35.331644');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (13, '20200005N00000', 31.896414, 112.63725, 39.325672, 991.80756, 35.9, 123.38, 54.5, 978.4, -4.0035877, -10.742744, -15.174328, 13.407532, '2026-05-15 23:00:35.346742');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (14, '20200005N00000', 33.072, 115.38072, 29.954449, 999.0707, 35.11, 113.75, 36.3, 992.9, -2.038002, 1.630722, -6.3455505, 6.1706543, '2026-05-15 23:00:35.359838');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (15, '20200005N00000', 34.906494, 120.305885, 22.55098, 1003.6215, 43.47, 128.66, 18.2, 1007.5, -8.563507, -8.354118, 4.350979, -3.878479, '2026-05-15 23:00:35.370560');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (16, '20200006N00000', 19.48721, 139.63052, 40.0482, 990.8032, 20.51, 139.25, 43.8, 986.9, -1.0227909, 0.38052368, -3.7518005, 3.9031982, '2026-05-15 23:00:35.383559');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (17, '20200006N00000', 20.630867, 139.78911, 46.31176, 985.7803, 21.42, 144.56, 52.6, 979.9, -0.7891331, -4.7708893, -6.2882385, 5.880249, '2026-05-15 23:00:35.402035');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (18, '20200006N00000', 21.57307, 137.92299, 57.098137, 977.2634, 21.31, 139.91, 61.4, 972.9, 0.26307106, -1.9870148, -4.3018646, 4.3634033, '2026-05-15 23:00:35.413601');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (19, '20200006N00000', 22.113768, 136.74492, 67.3845, 968.7058, 20.45, 134.95, 70.1, 965.9, 1.6637669, 1.7949219, -2.7154999, 2.8057861, '2026-05-15 23:00:35.424049');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (20, '20200006N00000', 23.448233, 135.46063, 78.126076, 959.8137, 21.55, 135.88, 78.9, 958.9, 1.8982334, -0.41937256, -0.7739258, 0.9136963, '2026-05-15 23:00:35.434622');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (21, '20200006N00000', 24.384092, 131.71048, 87.118004, 952.7734, 22.57, 139.71, 87.7, 951.9, 1.8140926, -7.999527, -0.5819931, 0.87335205, '2026-05-15 23:00:35.445499');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (22, '20200006N00000', 25.049057, 131.07784, 97.96471, 943.8066, 25.9, 137.15, 96.4, 944.8, -0.8509426, -6.072159, 1.5647049, -0.9934082, '2026-05-15 23:00:35.456298');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (23, '20200006N00000', 26.242853, 127.832085, 102.40423, 940.8474, 26.95, 122.28, 105.2, 937.8, -0.7071476, 5.552086, -2.7957687, 3.0474243, '2026-05-15 23:00:35.466937');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (24, '20200006N00000', 26.785906, 124.81797, 107.558044, 936.348, 27.66, 130.75, 92.1, 948.4, -0.874094, -5.9320297, 15.458046, -12.052002, '2026-05-15 23:00:35.478133');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (25, '20200006N00000', 28.518871, 122.90753, 98.14139, 944.3869, 26.2, 117.48, 78.9, 958.9, 2.3188705, 5.4275284, 19.241386, -14.513123, '2026-05-15 23:00:35.489279');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (26, '20200006N00000', 30.223557, 119.68937, 75.56697, 962.7125, 32.2, 119.85, 65.8, 969.4, -1.9764442, -0.16062927, 9.766968, -6.6875, '2026-05-15 23:00:35.501688');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (27, '20200006N00000', 30.584583, 115.29328, 54.018677, 980.0127, 33.09, 111.92, 52.6, 979.9, -2.5054169, 3.3732834, 1.4186783, 0.1126709, '2026-05-15 23:00:35.520833');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (28, '20200006N00000', 30.992401, 115.61661, 35.131413, 994.0002, 30.9, 114.83, 39.5, 990.4, 0.092401505, 0.78660583, -4.3685875, 3.6001587, '2026-05-15 23:00:35.535733');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (29, '20200006N00000', 32.167236, 117.52563, 25.37511, 1001.1964, 28.94, 115.83, 26.3, 1001.0, 3.2272358, 1.6956253, -0.9248886, 0.19641113, '2026-05-15 23:00:35.549243');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (30, '20200006N00000', 33.101288, 118.57866, 16.270134, 1007.6867, 37.7, 112.69, 15.0, 1010.0, -4.598713, 5.8886566, 1.270134, -2.3132935, '2026-05-15 23:00:35.562031');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (31, '20200009N00000', 23.555286, 140.70038, 47.15734, 984.67267, 24.9, 141.92, 60.0, 974.0, -1.3447132, -1.2196198, -12.842659, 10.672668, '2026-05-15 23:00:35.575539');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (32, '20200009N00000', 25.3, 140.2775, 57.491814, 976.07434, 28.4, 136.31, 72.0, 964.4, -3.1000004, 3.9674988, -14.508186, 11.674316, '2026-05-15 23:00:35.588655');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (33, '20200009N00000', 26.919445, 137.08731, 69.887985, 965.88434, 28.08, 139.57, 84.0, 954.8, -1.1605549, -2.4826965, -14.112015, 11.084351, '2026-05-15 23:00:35.601486');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (34, '20200009N00000', 28.810566, 134.47775, 79.07205, 958.6465, 31.1, 128.72, 96.1, 945.2, -2.2894344, 5.7577515, -17.027946, 13.446472, '2026-05-15 23:00:35.615659');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (35, '20200009N00000', 30.01853, 130.36482, 83.95851, 954.7897, 29.14, 136.07, 108.1, 935.5, 0.8785305, -5.705185, -24.141487, 19.289673, '2026-05-15 23:00:35.627491');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (36, '20200009N00000', 31.17856, 126.0526, 83.0099, 956.5017, 30.27, 132.49, 120.1, 925.9, 0.9085598, -6.4374084, -37.090096, 30.601685, '2026-05-15 23:00:35.639682');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (37, '20200009N00000', 31.520576, 122.76876, 79.541435, 959.3193, 32.67, 134.34, 132.1, 916.3, -1.1494217, -11.571236, -52.55857, 43.019287, '2026-05-15 23:00:35.650020');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (38, '20200009N00000', 30.735, 121.22746, 87.765724, 952.7646, 31.77, 136.55, 144.1, 906.7, -1.0349998, -15.32254, -56.334282, 46.064575, '2026-05-15 23:00:35.661183');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (39, '20200009N00000', 30.493973, 119.91496, 88.22858, 952.82434, 35.99, 130.35, 126.1, 921.1, -5.496029, -10.435043, -37.87142, 31.724365, '2026-05-15 23:00:35.675110');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (40, '20200009N00000', 31.105135, 120.79499, 89.16121, 952.1887, 39.9, 113.82, 108.1, 935.5, -8.794867, 6.974991, -18.93879, 16.68872, '2026-05-15 23:00:35.694138');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (41, '20200009N00000', 32.304974, 118.128006, 69.92004, 967.86426, 39.14, 130.67, 90.1, 950.0, -6.835026, -12.541992, -20.179962, 17.864258, '2026-05-15 23:00:35.709817');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (42, '20200009N00000', 33.64929, 118.579765, 48.92677, 984.67365, 41.0, 108.64, 72.0, 964.4, -7.350712, 9.939766, -23.07323, 20.27362, '2026-05-15 23:00:35.724372');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (43, '20200009N00000', 34.726322, 119.0867, 30.688034, 998.0836, 44.55, 126.3, 54.0, 978.8, -9.823677, -7.2133026, -23.311966, 19.28363, '2026-05-15 23:00:35.738536');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (44, '20200009N00000', 37.395565, 123.04514, 19.022213, 1006.48676, 35.8, 128.21, 36.0, 993.2, 1.5955658, -5.1648636, -16.977787, 13.286743, '2026-05-15 23:00:35.751421');
INSERT INTO `prediction_results` (`id`, `typhoon_id`, `pred_lat`, `pred_lon`, `pred_wmo_wind`, `pred_wmo_pres`, `true_lat`, `true_lon`, `true_wmo_wind`, `true_wmo_pres`, `error_lat`, `error_lon`, `error_wmo_wind`, `error_wmo_pres`, `created_at`) VALUES (45, '20200009N00000', 38.988914, 125.907234, 15.114361, 1009.858, 43.84, 117.94, 18.0, 1007.6, -4.8510857, 7.9672318, -2.8856392, 2.2579956, '2026-05-15 23:00:35.762849');

SET FOREIGN_KEY_CHECKS=1;
