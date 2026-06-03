# Database Documentation

## Overview
This document provides a comprehensive guide to the database schema for the Web Development project. The system uses **SQLAlchemy ORM** with **Flask-SQLAlchemy** integration and supports three types of users: Admin, Company, and Freelancer.

---

## Database Architecture

### Database Type
- **ORM Framework**: Flask-SQLAlchemy
- **Database Compatibility**: SQLAlchemy supports multiple databases (SQLite, PostgreSQL, MySQL, etc.)
- **Python Version**: 3.14+

---

## Core Tables

### 1. **User Table**
Base user account model for all users in the system.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique user identifier |
| `username` | String(80) | UNIQUE, NOT NULL | User's unique username |
| `email` | String(120) | UNIQUE, NOT NULL | User's email address |
| `password` | String(120) | NOT NULL | Hashed password |
| `role` | Enum(UserRole) | NOT NULL, DEFAULT: FREELANCER | User role (admin, company, freelancer) |
| `created_at` | DateTime | DEFAULT: current_timestamp | Account creation timestamp |

**Enum Values - UserRole**:
- `ADMIN` - "admin"
- `COMPANY` - "company"
- `FREELANCER` - "freelancer"

---

### 2. **Company Profile Table**
Extended profile for users with company role.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique profile identifier |
| `user_id` | Integer | FOREIGN KEY (user.id), UNIQUE, NOT NULL | Reference to User account |
| `company_name` | String(120) | NOT NULL | Official company name |
| `services` | Text | NULLABLE | Description of services offered |
| `verified` | Boolean | DEFAULT: False | Company verification status |

**Relationships**:
- One-to-One relationship with **User** table (one user can have one company profile)

---

### 3. **Freelance Profile Table**
Extended profile for users with freelancer role.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique profile identifier |
| `user_id` | Integer | FOREIGN KEY (user.id), UNIQUE, NOT NULL | Reference to User account |
| `skills` | Text | NULLABLE | Comma-separated list of skills |
| `portfolio_link` | String(255) | NULLABLE | URL to freelancer's portfolio |

**Relationships**:
- One-to-One relationship with **User** table (one user can have one freelancer profile)

---

### 4. **Tender Table**
Projects/jobs posted by companies for freelancers to apply to.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique tender identifier |
| `title` | String(255) | NOT NULL | Project title |
| `description` | Text | NULLABLE | Detailed project description |
| `company_id` | Integer | FOREIGN KEY (companyprofile.id), NOT NULL | Company posting the tender |
| `created_at` | DateTime | DEFAULT: current_timestamp | Tender creation timestamp |
| `status` | String(50) | NOT NULL, DEFAULT: "open" | Tender status (open, closed, completed, etc.) |
| `start_date` | DateTime | NOT NULL | Project start date |
| `end_date` | DateTime | NOT NULL | Project end date |

**Relationships**:
- Many-to-One with **Company Profile** (many tenders can be posted by one company)
- One-to-Many with **Tender Application** (one tender can have multiple applications)

---

### 5. **Tender Application Table**
Freelancer applications for specific tenders.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique application identifier |
| `user_id` | Integer | FOREIGN KEY (user.id), NOT NULL | Freelancer applying (User ID) |
| `tender_id` | Integer | FOREIGN KEY (tender.id), NOT NULL | Tender being applied to |
| `message` | Text | NULLABLE | Freelancer's cover message/proposal |
| `proposed_price` | Float | NULLABLE | Proposed bid amount |
| `status` | String(20) | DEFAULT: "pending" | Application status (pending, accepted, rejected, withdrawn, etc.) |
| `created_at` | DateTime | DEFAULT: utcnow | Application submission timestamp |

**Relationships**:
- Many-to-One with **User** (many applications from different freelancers)
- Many-to-One with **Tender** (many applications per tender)

---

### 6. **Meeting Table**
Communication/meeting scheduling between users.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique meeting identifier |
| `title` | String(255) | NOT NULL | Meeting title/subject |
| `description` | Text | NULLABLE | Meeting details/agenda |
| `scheduled_time` | DateTime | NOT NULL | When the meeting is scheduled |
| `receiver_id` | Integer | FOREIGN KEY (user.id), NOT NULL | Meeting recipient User ID |
| `sender_id` | Integer | FOREIGN KEY (user.id), NOT NULL | Meeting initiator User ID |
| `created_at` | DateTime | DEFAULT: current_timestamp | Meeting creation timestamp |
| `status` | String(50) | NOT NULL, DEFAULT: "pending" | Meeting status (pending, accepted, declined, completed, etc.) |

**Relationships**:
- Many-to-One with **User** for sender (as sender_id)
- Many-to-One with **User** for receiver (as receiver_id)

---

### 7. **Review Table**
Ratings and reviews between users.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | Integer | PRIMARY KEY | Unique review identifier |
| `rating` | Integer | NOT NULL | Rating score (typically 1-5) |
| `comment` | Text | NULLABLE | Review text/feedback |
| `reviewer_id` | Integer | FOREIGN KEY (user.id), NOT NULL | User giving the review |
| `reviewee_id` | Integer | FOREIGN KEY (user.id), NOT NULL | User being reviewed |
| `created_at` | DateTime | DEFAULT: current_timestamp | Review creation timestamp |

**Relationships**:
- Many-to-One with **User** for reviewer (foreign_keys=[reviewer_id])
  - Backref: `given_reviews` - all reviews given by a user
- Many-to-One with **User** for reviewee (foreign_keys=[reviewee_id])
  - Backref: `received_reviews` - all reviews received by a user

---

### 8. **Association Table**
Many-to-Many relationship junction table (currently configured but details to be defined).

**Purpose**: For future many-to-many relationships between entities.

---

## Entity Relationship Diagram (ERD)

```
┌─────────────┐
│    User     │
│─────────────│
│ id (PK)     │
│ username    │
│ email       │
│ password    │
│ role        │
│ created_at  │
└──────┬──────┘
       │
       ├─────────────────────────────────────┐
       │                                     │
   1:1 │                               1:1   │
   ┌───▼──────────────┐      ┌──────────────▼──┐
   │ CompanyProfile   │      │ FreelanceProfile │
   │─────────────────│      │──────────────────│
   │ id (PK)         │      │ id (PK)          │
   │ user_id (FK)    │      │ user_id (FK)     │
   │ company_name    │      │ skills           │
   │ services        │      │ portfolio_link   │
   │ verified        │      └──────────────────┘
   └─────┬───────────┘
         │
         │ 1:N
         ▼
    ┌─────────────┐
    │   Tender    │
    │─────────────│
    │ id (PK)     │
    │ title       │
    │ description │
    │ company_id  │
    │ start_date  │
    │ end_date    │
    │ created_at  │
    │ status      │
    └──────┬──────┘
           │
           │ 1:N
           ▼
   ┌──────────────────────┐
   │ TenderApplication    │
   │──────────────────────│
   │ id (PK)              │
   │ user_id (FK)         │
   │ tender_id (FK)       │
   │ message              │
   │ proposed_price       │
   │ status               │
   │ created_at           │
   └──────────────────────┘

User (1:N) ─── Meeting (Many users as sender/receiver)

User (1:N) ─── Review (Many reviews between users)
      ▲
      └─ reviewer_id & reviewee_id relationships
```

---

## Key Features & Constraints

### Unique Constraints
- `User.username` - One username per user
- `User.email` - One email per user
- `CompanyProfile.user_id` - One company profile per user
- `FreelanceProfile.user_id` - One freelance profile per user

### Foreign Key Relationships
- All profile tables reference `User.id`
- `Tender.company_id` → `CompanyProfile.id`
- `TenderApplication` → Both `User.id` and `Tender.id`
- `Meeting` → Both `User.id` (sender & receiver)
- `Review` → Both `User.id` (reviewer & reviewee)

### Default Values
- `User.role` - Defaults to FREELANCER
- `CompanyProfile.verified` - Defaults to False
- `Tender.status` - Defaults to "open"
- `TenderApplication.status` - Defaults to "pending"
- `Meeting.status` - Defaults to "pending"
- All `created_at` fields - Defaults to current timestamp

---

## Workflow & Use Cases

### 1. User Registration Flow
1. User creates account in **User** table
2. Based on `role`, user profile created in either **CompanyProfile** or **FreelanceProfile**
3. Companies can post **Tenders**

### 2. Tender Application Flow
1. Company posts a **Tender**
2. Freelancers create **TenderApplications** with proposed prices
3. Status progresses: pending → accepted/rejected

### 3. Communication Flow
1. Users can schedule **Meetings** with each other
2. Meetings have sender/receiver structure
3. Status can be: pending, accepted, declined, completed

### 4. Rating & Reviews
1. After project completion, users can leave **Reviews**
2. Bidirectional - both reviewee and reviewer tracked
3. Reviews are tied to specific users

---

## Relationships Summary

| From Table | To Table | Type | Via Field |
|------------|----------|------|-----------|
| User | CompanyProfile | 1:1 | user_id |
| User | FreelanceProfile | 1:1 | user_id |
| CompanyProfile | Tender | 1:N | company_id |
| Tender | TenderApplication | 1:N | tender_id |
| User | TenderApplication | 1:N | user_id |
| User | Meeting | 1:N | sender_id |
| User | Meeting | 1:N | receiver_id |
| User | Review | 1:N | reviewer_id |
| User | Review | 1:N | reviewee_id |

---

## Indexes & Performance Considerations

### Recommended Indexes
- `User.username` - For quick login lookups
- `User.email` - For email verification
- `CompanyProfile.user_id` - For profile lookup
- `FreelanceProfile.user_id` - For profile lookup
- `Tender.company_id` - For listing company tenders
- `TenderApplication.tender_id` - For listing applications per tender
- `TenderApplication.user_id` - For listing user's applications
- `Meeting.sender_id`, `Meeting.receiver_id` - For message queries
- `Review.reviewer_id`, `Review.reviewee_id` - For user review queries

---

## Future Enhancements

1. **Association Table** - Implement many-to-many relationships (e.g., tender categories, skill tags)
2. **Portfolio Items** - Dedicated table for freelancer portfolio pieces
3. **Messages/Chat** - Real-time messaging between users
4. **Dispute Resolution** - Handling disputes between parties
5. **Payment Tracking** - Transaction and payment history
6. **Notifications** - User notification preferences and log

---

## Database Initialization

