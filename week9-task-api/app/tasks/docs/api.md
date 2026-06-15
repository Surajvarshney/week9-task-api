# Task Management API

## Base URL
http://localhost:5000/api

## Register User
POST /auth/register

Body:
{
  "username": "john",
  "email": "john@test.com", 
  "password": "123456"
}

## Login
POST /auth/login

Body:
{
  "email": "john@test.com",
  "password": "123456"
}

## Get Tasks (Need Token)
GET /tasks/

Headers:
Authorization: Bearer your_token_here