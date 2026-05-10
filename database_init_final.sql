-- =====================================================================
-- 求职分析系统
-- 版本: v1.0
-- 数据库: MySQL 8.x
-- 字符集: utf8mb4
-- 修改说明:
-- =====================================================================
-- 强制客户端连接字符集为 utf8mb4，避免 Windows 下 mysql 客户端默认 gbk 导致中文写入报 1366
SET NAMES utf8mb4;
SET CHARACTER_SET_CLIENT = utf8mb4;
SET CHARACTER_SET_CONNECTION = utf8mb4;
SET CHARACTER_SET_RESULTS = utf8mb4;

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `jobs`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `jobs`;

-- 关闭外键检查，便于重建
SET FOREIGN_KEY_CHECKS = 0;

-- =====================================================================
-- 1. 用户与画像
-- =====================================================================

DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT COMMENT '用户ID',
    `username`     VARCHAR(64)  NOT NULL COMMENT '用户名',
    `display_name` VARCHAR(64)  NULL     COMMENT '展示名称',
    `email`        VARCHAR(128) NULL     COMMENT '邮箱',
    `phone`        VARCHAR(32)  NULL     COMMENT '手机号',
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_users_username` (`username`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '用户表';

DROP TABLE IF EXISTS `user_profiles`;
CREATE TABLE `user_profiles` (
    `id`               BIGINT      NOT NULL AUTO_INCREMENT COMMENT '画像ID',
    `user_id`          BIGINT      NOT NULL COMMENT '用户ID',
    `raw_text`         LONGTEXT    NULL     COMMENT '用户原始非结构化输入',
    `summary`          TEXT        NULL     COMMENT '自我评价/总结',
    `target_position`  VARCHAR(128) NULL    COMMENT '目标岗位',
    `target_industry`  VARCHAR(128) NULL    COMMENT '目标行业',
    `target_city`      VARCHAR(64)  NULL    COMMENT '目标城市',
    `expected_salary`  VARCHAR(64)  NULL    COMMENT '期望薪资',
    `job_type`         VARCHAR(32)  NULL    COMMENT '工作类型(全职/实习等)',
    `parsed_json`      LONGTEXT    NULL     COMMENT '大模型解析后的结构化JSON',
    `created_at`       DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at`       DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_user_profiles_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '用户求职画像主表';

DROP TABLE IF EXISTS `educations`;
CREATE TABLE `educations` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`      BIGINT       NOT NULL,
    `school`       VARCHAR(128) NULL COMMENT '学校',
    `degree`       VARCHAR(32)  NULL COMMENT '学历(本科/硕士/博士)',
    `major`        VARCHAR(128) NULL COMMENT '专业',
    `start_date`   VARCHAR(16)  NULL COMMENT '开始时间',
    `end_date`     VARCHAR(16)  NULL COMMENT '结束时间',
    `description`  TEXT         NULL COMMENT '在校经历描述',
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_educations_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '教育经历';

DROP TABLE IF EXISTS `work_experiences`;
CREATE TABLE `work_experiences` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`      BIGINT       NOT NULL,
    `company`      VARCHAR(128) NULL COMMENT '公司',
    `position`     VARCHAR(128) NULL COMMENT '岗位',
    `start_date`   VARCHAR(16)  NULL,
    `end_date`     VARCHAR(16)  NULL,
    `description`  TEXT         NULL COMMENT '工作内容描述',
    `achievements` TEXT         NULL COMMENT '工作成果',
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_work_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '实习/工作经历';

DROP TABLE IF EXISTS `project_experiences`;
CREATE TABLE `project_experiences` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`      BIGINT       NOT NULL,
    `name`         VARCHAR(128) NULL COMMENT '项目名称',
    `role`         VARCHAR(128) NULL COMMENT '担任角色',
    `start_date`   VARCHAR(16)  NULL,
    `end_date`     VARCHAR(16)  NULL,
    `tech_stack`   VARCHAR(255) NULL COMMENT '技术栈',
    `description`  TEXT         NULL COMMENT '项目描述',
    `achievements` TEXT         NULL COMMENT '项目成果',
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_project_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '项目经历';

DROP TABLE IF EXISTS `user_skills`;
CREATE TABLE `user_skills` (
    `id`         BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`    BIGINT       NOT NULL,
    `name`       VARCHAR(64)  NOT NULL COMMENT '技能名',
    `level`      VARCHAR(32)  NULL     COMMENT '熟练度(熟练/掌握/了解)',
    `category`   VARCHAR(32)  NULL     COMMENT '类别(编程/工具/语言)',
    `created_at` DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_user_skills_user` (`user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '用户技能';

-- =====================================================================
-- 2. 岗位
-- =====================================================================

DROP TABLE IF EXISTS `jobs`;
CREATE TABLE `jobs` (
    `id`              BIGINT       NOT NULL AUTO_INCREMENT,
    `source`          VARCHAR(64)  NULL     COMMENT '岗位来源(招聘平台名)',
    `external_id`     VARCHAR(128) NULL     COMMENT '来源平台原始ID',
    `title`           VARCHAR(255) NOT NULL COMMENT '岗位标题',
    `company`         VARCHAR(128) NULL     COMMENT '公司',
    `city`            VARCHAR(64)  NULL     COMMENT '工作城市',
    `salary`          VARCHAR(64)  NULL     COMMENT '薪资范围',
    `salary_min`      INT          NULL     COMMENT '薪资下限(月薪/k)',
    `salary_max`      INT          NULL     COMMENT '薪资上限(月薪/k)',
    `experience`      VARCHAR(64)  NULL     COMMENT '经验要求',
    `degree`          VARCHAR(32)  NULL     COMMENT '学历要求',
    `industry`        VARCHAR(128) NULL     COMMENT '所属行业',
    `job_type`        VARCHAR(32)  NULL     COMMENT '工作类型',
    `description`     LONGTEXT     NULL     COMMENT '岗位描述',
    `responsibilities` LONGTEXT    NULL     COMMENT '岗位职责',
    `requirements`    LONGTEXT     NULL     COMMENT '任职要求',
    `keywords`        VARCHAR(512) NULL     COMMENT '提取的关键词(逗号分隔)',
    `skills`          VARCHAR(512) NULL     COMMENT '提取的技能要求(逗号分隔)',
    `parsed_json`     LONGTEXT     NULL     COMMENT '大模型抽取后的结构化JSON',
    `url`             VARCHAR(512) NULL     COMMENT '岗位详情链接',
    `posted_at`       VARCHAR(32)  NULL     COMMENT '发布时间(原始字符串)',
    `status`          VARCHAR(16)  NOT NULL DEFAULT 'active' COMMENT '状态(active/expired)',
    `created_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_jobs_title` (`title`),
    KEY `idx_jobs_city` (`city`),
    KEY `idx_jobs_industry` (`industry`),
    KEY `idx_jobs_source_ext` (`source`, `external_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '岗位主表';

-- =====================================================================
-- 3. 匹配结果
-- =====================================================================

DROP TABLE IF EXISTS `match_results`;
CREATE TABLE `match_results` (
    `id`             BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`        BIGINT       NOT NULL,
    `job_id`         BIGINT       NOT NULL,
    `match_round`    VARCHAR(64)  NULL  COMMENT '匹配批次ID',
    `rule_score`     DECIMAL(6,2) NULL  COMMENT '规则评分(0-100)',
    `llm_score`      DECIMAL(6,2) NULL  COMMENT 'LLM重排评分(0-100)',
    `final_score`    DECIMAL(6,2) NULL  COMMENT '最终评分(0-100)',
    `skill_score`    DECIMAL(6,2) NULL  COMMENT '技能维度评分',
    `experience_score` DECIMAL(6,2) NULL COMMENT '经验维度评分',
    `degree_score`   DECIMAL(6,2) NULL  COMMENT '学历维度评分',
    `intent_score`   DECIMAL(6,2) NULL  COMMENT '求职意向匹配评分',
    `keyword_score`  DECIMAL(6,2) NULL  COMMENT '关键词覆盖评分',
    `reason`         TEXT         NULL  COMMENT '推荐理由(LLM输出)',
    `gaps`           TEXT         NULL  COMMENT '能力差距(LLM输出)',
    `tips`           TEXT         NULL  COMMENT '面试/简历建议',
    `rank`           INT          NULL  COMMENT '排名',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_match_user` (`user_id`),
    KEY `idx_match_job` (`job_id`),
    KEY `idx_match_round` (`match_round`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '岗位匹配结果';

-- =====================================================================
-- 4. 简历
-- =====================================================================

DROP TABLE IF EXISTS `resumes`;
CREATE TABLE `resumes` (
    `id`             BIGINT       NOT NULL AUTO_INCREMENT,
    `user_id`        BIGINT       NOT NULL,
    `job_id`         BIGINT       NULL  COMMENT '目标岗位ID(可空表示通用简历)',
    `title`          VARCHAR(255) NULL  COMMENT '简历标题',
    `content_json`   LONGTEXT     NULL  COMMENT 'LLM生成的结构化简历内容',
    `file_path`      VARCHAR(512) NULL  COMMENT '导出Word文件相对路径',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_resumes_user` (`user_id`),
    KEY `idx_resumes_job` (`job_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '简历生成记录';

-- =====================================================================
-- 5. Prompt 模板与大模型日志
-- =====================================================================

DROP TABLE IF EXISTS `prompt_templates`;
CREATE TABLE `prompt_templates` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT,
    `code`         VARCHAR(64)  NOT NULL COMMENT '模板编码(profile_extract/job_extract/match_rerank/resume_generate)',
    `name`         VARCHAR(128) NOT NULL COMMENT '模板名称',
    `version`      VARCHAR(32)  NOT NULL DEFAULT 'v1' COMMENT '版本',
    `system_prompt` LONGTEXT    NULL     COMMENT 'system prompt',
    `user_prompt`  LONGTEXT     NULL     COMMENT 'user prompt 模板(支持 {placeholder})',
    `description`  VARCHAR(255) NULL,
    `is_active`    TINYINT      NOT NULL DEFAULT 1 COMMENT '是否启用',
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_prompt_code_ver` (`code`, `version`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT 'Prompt模板表';

DROP TABLE IF EXISTS `llm_logs`;
CREATE TABLE `llm_logs` (
    `id`           BIGINT       NOT NULL AUTO_INCREMENT,
    `scene`        VARCHAR(64)  NOT NULL COMMENT '场景(profile_extract/job_extract/match_rerank/resume_generate)',
    `model`        VARCHAR(64)  NULL     COMMENT '模型名',
    `provider`     VARCHAR(64)  NULL     COMMENT '提供方',
    `prompt`       LONGTEXT     NULL     COMMENT '完整Prompt',
    `response`     LONGTEXT     NULL     COMMENT '完整响应',
    `tokens_input` INT          NULL,
    `tokens_output` INT         NULL,
    `latency_ms`   INT          NULL     COMMENT '响应耗时(ms)',
    `status`       VARCHAR(16)  NOT NULL DEFAULT 'success' COMMENT 'success/error',
    `error_msg`    TEXT         NULL,
    `created_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_llm_logs_scene` (`scene`),
    KEY `idx_llm_logs_created` (`created_at`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '大模型调用日志';

-- =====================================================================
-- 6. 实验评估
-- =====================================================================

DROP TABLE IF EXISTS `evaluation_cases`;
CREATE TABLE `evaluation_cases` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT,
    `scene`         VARCHAR(64)  NOT NULL COMMENT '场景',
    `name`          VARCHAR(128) NOT NULL COMMENT '样本名',
    `input_json`    LONGTEXT     NULL     COMMENT '输入数据JSON',
    `expected_json` LONGTEXT     NULL     COMMENT '标准答案JSON',
    `tags`          VARCHAR(255) NULL     COMMENT '标签(专业/求职方向)',
    `created_at`    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_eval_cases_scene` (`scene`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '评估测试集';

DROP TABLE IF EXISTS `evaluation_runs`;
CREATE TABLE `evaluation_runs` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT,
    `scene`         VARCHAR(64)  NOT NULL,
    `name`          VARCHAR(128) NOT NULL COMMENT '实验名',
    `prompt_code`   VARCHAR(64)  NULL     COMMENT '使用的Prompt编码',
    `prompt_version` VARCHAR(32) NULL     COMMENT '使用的Prompt版本',
    `model`         VARCHAR(64)  NULL,
    `total_cases`   INT          NULL,
    `passed_cases`  INT          NULL,
    `accuracy`      DECIMAL(6,2) NULL     COMMENT '准确率(%)',
    `avg_latency`   INT          NULL     COMMENT '平均耗时(ms)',
    `extra_metrics` LONGTEXT     NULL     COMMENT '其他指标JSON',
    `status`        VARCHAR(16)  NOT NULL DEFAULT 'finished',
    `created_at`    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_eval_runs_scene` (`scene`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '实验运行记录';

DROP TABLE IF EXISTS `evaluation_results`;
CREATE TABLE `evaluation_results` (
    `id`            BIGINT       NOT NULL AUTO_INCREMENT,
    `run_id`        BIGINT       NOT NULL,
    `case_id`       BIGINT       NOT NULL,
    `output_json`   LONGTEXT     NULL,
    `passed`        TINYINT      NULL     COMMENT '是否通过',
    `score`         DECIMAL(6,2) NULL,
    `latency_ms`    INT          NULL,
    `diff`          TEXT         NULL     COMMENT '与标准答案差异',
    `created_at`    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_eval_results_run` (`run_id`),
    KEY `idx_eval_results_case` (`case_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '评估结果明细';

-- =====================================================================
-- 7. 初始化数据
-- =====================================================================

-- 默认演示用户
INSERT INTO `users` (`id`, `username`, `display_name`, `email`, `phone`)
VALUES (1, 'demo', '演示用户', 'demo@example.com', '13800000000');

-- 默认 Prompt 模板（具体内容由后端代码兜底，此处仅占位/可被后台覆盖）
INSERT INTO `prompt_templates` (`code`, `name`, `version`, `system_prompt`, `user_prompt`, `description`, `is_active`)
VALUES
('profile_extract', '用户画像抽取', 'v1',
 '你是一名专业的求职信息分析助手，擅长从中文非结构化文本中抽取结构化求职信息。请始终输出严格符合 JSON Schema 的 JSON，不要输出任何解释。',
 '请从下面的用户自述中抽取结构化求职信息，输出 JSON。\n用户自述:\n{raw_text}\n\n要求:\n1. 字段缺失时填 null 或空数组，不要捏造。\n2. 严格按 JSON 输出。\n3. 字段包括: target_position, target_industry, target_city, expected_salary, job_type, summary, educations[], work_experiences[], project_experiences[], skills[]。',
 '从用户自述抽取结构化画像', 1),
('job_extract', '岗位特征抽取', 'v1',
 '你是岗位信息分析助手，从中文岗位描述中抽取结构化要求，输出严格 JSON。',
 '岗位标题: {title}\n岗位描述:\n{description}\n\n请输出 JSON，字段包含: skills[], keywords[], experience_required, degree_required, responsibilities_summary, key_points[]。',
 '从岗位JD中抽取技能与关键词', 1),
('match_rerank', '岗位匹配重排', 'v1',
 '你是求职岗位匹配专家，结合用户画像与岗位要求给出匹配度评分、推荐理由、能力差距、建议。请输出严格 JSON。',
 '用户画像: {profile_json}\n候选岗位列表: {jobs_json}\n\n请对每个岗位输出 JSON 数组，每项字段: job_id, score(0-100), reason, gaps, tips。',
 '基于LLM对Top-N岗位进行语义重排', 1),
('resume_generate', '定制化简历生成', 'v1',
 '你是专业中文简历撰写顾问，根据目标岗位和用户画像生成针对性强、突出匹配点的中文简历内容。请输出严格 JSON。',
 '目标岗位: {job_json}\n用户画像: {profile_json}\n\n请输出 JSON，字段包括: name, contact, summary, highlights[], educations[], work_experiences[], project_experiences[], skills[], self_evaluation。请基于用户已有信息进行优化表达，不得编造未提供的经历。',
 '针对目标岗位生成定制化简历', 1);

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================================
-- 初始化结束
-- =====================================================================
