
# Restaurant Table Queue and Wait Time Estimator

## Project Overview

The Restaurant Table Queue and Wait Time Estimator is a Python-based application developed using Object-Oriented Programming.

It helps restaurant staff manage customer waiting queues, assign suitable tables, and estimate customer waiting times.

## Main Features

- Customer Registration
- Manage Customer Waiting Queue
- Record Number of Guests
- Automatic Wait Time Estimation
- Table Capacity Management
- Automatic Table Assignment
- Complete Table Service
- Available and Occupied Table Status
- JSON Data Storage
- Graphical User Interface

## Technologies Used

- Python
- Tkinter
- JSON
- Object-Oriented Programming
- Visual Studio Code

## Project Structure

```text
Restaurant-Table-Queue-and-Wait-Time-Estimator/
│
├── main.py
├── config.py
├── models.py
├── storage.py
├── services.py
├── gui.py
├── README.md
├── .gitignore
│
└── data/
    ├── parties.json
    └── tables.json
```

## Installation and Setup

1. Install Python.
2. Clone or download this repository.
3. Open the project folder in Visual Studio Code.
4. Open the terminal.
5. Run the application:

```bash
python main.py
```

## Wait Time Calculation

The application estimates waiting time based on:

- Number of customers in the queue.
- Restaurant table capacity.
- Current table availability.
- Average dining duration.

The default average dining duration is 60 minutes.

## OOP Concepts Used

- Classes and Objects
- Encapsulation
- Constructors
- Methods
- Object Relationships

## Data Storage

Customer queue records and table information are stored in JSON files.

## Project Purpose

This project demonstrates the practical implementation of Python programming and Object-Oriented Programming concepts in restaurant management.
