# TaskFlow
A full-stack Flask web application for managing projects, boards, and tasks through a structured workflow. Designed to help individuals and teams organize work, track progress, manage deadlines, and gain insights through reporting dashboards.

**Overview**

TaskFlow is a project and task management platform inspired by modern productivity tools such as Trello and Jira.

**The application allows users to:**

Create and manage project boards
Organize tasks using workflow statuses
Assign tasks to users
Track deadlines and overdue work
Monitor project progress through reports
Star and archive boards for better organization

This project was built to demonstrate backend development, database design, authentication systems, CRUD operations, relational data modeling, and dashboard/reporting functionality using Flask and SQLAlchemy.

**Features**
User Management
User registration
Secure login/logout system
Password hashing using Werkzeug Security
Session-based authentication
Protected routes using custom decorators
Board Management
Create project boards
Edit board information
Delete boards
Star important boards
Archive completed boards
View active, starred, and archived boards
Task Management
Create tasks within boards
Edit existing tasks
Delete tasks
Assign tasks to users
Set priorities
Set due dates
Move tasks through workflow stages
Workflow Tracking

**Task statuses include:**
To Do
In Progress
Done

Users can track work progress throughout the project lifecycle.

Deadline Monitoring
Overdue task detection
Upcoming deadline alerts
Backlog management view
Timeline view sorted by due dates
Reporting Dashboard

**Comprehensive reporting features including:**
Total boards
Active boards
Archived boards
Starred boards
Total tasks
Tasks in progress
Completed tasks
Overdue tasks
Upcoming deadlines
Personal Productivity
View tasks assigned to the current user
Track workload and responsibilities
Personal reporting dashboard

**Technologies Used**
Backend
Python
Flask
Database
SQLite
SQLAlchemy ORM
Authentication & Security
Flask Sessions
Werkzeug Password Hashing
Frontend
HTML5
CSS3
Jinja2 Templates
Libraries
Flask
Flask-SQLAlchemy
SQLAlchemy
python-dotenv
Werkzeug
Development Tools
PyCharm
Git
GitHub
Technical Highlights
Authentication & Authorization

**Implemented a secure authentication system using:**
Password hashing with generate_password_hash()
Password verification with check_password_hash()
Session-based user authentication
Custom @login_required decorator
Route protection and access control
Relational Database Design

**The application uses multiple related entities:**
User
Stores account information and authentication details.
Board
Represents a project workspace.
Task
Represents individual work items linked to boards.

**Relationships**
One User → Many Boards
One Board → Many Tasks
One User → Many Assigned Tasks

This demonstrates practical relational database modeling using SQLAlchemy ORM.

**CRUD Operations**
**Full Create, Read, Update, Delete functionality implemented for:**
Users
Boards
Tasks
Business Logic

**Implemented custom productivity features:**
Board archiving
Board starring
Task assignment
Deadline monitoring
Overdue task detection
Upcoming task alerts
Dashboard Analytics

**Generated real-time project statistics including:**
Productivity metrics
Completion tracking
Board activity monitoring
Task status distribution
Data Validation

**Implemented validation for:**
Duplicate users
Password confirmation
Board existence checks
Authorization checks
Session validation


