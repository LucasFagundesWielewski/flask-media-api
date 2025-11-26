# Simple Social

A simplified social network application for sharing images and videos, built with FastAPI and Streamlit.

## Description

Simple Social is a platform where users can create accounts, log in, share images and videos with captions, and view a feed with posts from all users. The application uses ImageKit for media processing and storage, offering automatic image and video transformations.

## Technologies Used

### Backend
- FastAPI - Modern and fast web framework for building APIs
- FastAPI Users - Complete authentication and user management system
- SQLAlchemy - ORM for database management
- SQLite - Relational database (via aiosqlite for asynchronous operations)
- ImageKit - Media processing and delivery service
- JWT - Token-based authentication

### Frontend
- Streamlit - Framework for creating interactive web interfaces
- Requests - HTTP client for API communication

## Project Structure

```
saveVideoProject/
├── app/
│   ├── app.py          # Main FastAPI application and routes
│   ├── db.py           # Database models and configuration
│   ├── users.py        # Authentication and user management configuration
│   ├── schemas.py      # Pydantic schemas for data validation
│   ├── images.py       # ImageKit configuration
│   └── frontend.py     # Streamlit interface
├── main.py             # Backend server entry point
├── pyproject.toml      # Project dependencies and configuration
└── .env                # Environment variables (not versioned)
```

## Features

- User registration and authentication with JWT
- Image and video upload
- Add captions to posts
- Chronological feed with posts from all users
- Delete own posts
- Automatic media transformations via ImageKit
- Responsive and modern interface

## Setup

### Prerequisites

- Python 3.14 or higher
- ImageKit account (for media processing)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd saveVideoProject
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
pip install -e .
```

3. Configure environment variables:

Create a `.env` file in the project root with the following variables:

```env
# JWT Secret - Generate a random secret key for production
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite+aiosqlite:///./test.db

# ImageKit
IMAGEKIT_PRIVATE_KEY=your-imagekit-private-key
IMAGEKIT_PUBLIC_KEY=your-imagekit-public-key
IMAGEKIT_URL=your-imagekit-endpoint
```

### Running

1. Start the backend server (in one terminal):
```bash
python main.py
```
The server will be available at `http://localhost:8000`

2. Start the Streamlit frontend (in another terminal):
```bash
streamlit run app/frontend.py
```
The interface will be available at `http://localhost:8501`

## Usage

1. Access the Streamlit interface in your browser
2. Create an account with email and password
3. Log in with your credentials
4. Use the sidebar navigation to switch between Feed and Upload
5. Share images or videos with captions
6. View and interact with posts in the feed

## Security

- Passwords are hashed before being stored in the database
- JWT-based authentication with access tokens
- Sensitive variables stored in .env file (not versioned)
- Ownership validation before allowing post deletion

## API Endpoints

### Authentication
- `POST /auth/jwt/login` - User login
- `POST /auth/register` - New user registration
- `POST /auth/forgot-password` - Password reset request
- `POST /auth/reset-password` - Password reset

### Users
- `GET /users/me` - Get authenticated user information

### Posts
- `POST /upload` - Upload new media with caption
- `GET /feed` - Get all posts ordered by date
- `DELETE /posts/{post_id}` - Delete a post (author only)

## Data Models

### User
- id (UUID)
- email (String, unique)
- hashed_password (String)
- is_active (Boolean)
- is_superuser (Boolean)
- is_verified (Boolean)

### Post
- id (UUID)
- user_id (UUID, foreign key)
- caption (Text)
- url (String)
- file_type (String)
- file_name (String)
- created_at (DateTime)

## Development

The project uses SQLAlchemy with asynchronous support for better performance. ImageKit automatically processes uploaded media, applying transformations such as resizing and optimization.

## License

This project is provided as is, without warranties.
