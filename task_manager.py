# ===== Importing external modules ===========
"""This is the section where you will import modules"""
from tabulate import tabulate
from datetime import date, datetime
import os
import ast


class User:
    def __init__(self, user_name, password):
        self.user_name = user_name
        self.password = password

    def isAdmin(self):
        """
        Returns whether or not the user is an admin

        Returns:
        boolean: whether or not the user is an admin
        """
        return False


class Admin(User):
    def isAdmin(self):
        """
        Returns whether or not the user is an admin

        Returns:
        boolean: whether or not the user is an admin
        """
        return True


class Task:
    def __init__(self, user, title, description, date_assigned, date_due, completed):
        self.user = user
        self.title = title
        self.description = description
        self.date_assigned = date_assigned
        self.date_due = date_due
        self.completed = completed

    def __str__(self):
        return f"""
        _______________________
        Task:    {self.title}
        Assigned to:    {self.user}
        Date Assigned:  {self.date_assigned}
        Due Date:   {self.date_due}
        Task Complete?  {self.completed}
        Task Description:
        {self.description}
        ______________________
"""

    def mark_complete(self):
        """
        changes the completed attribute of the object to "Yes"
        """
        self.completed = "Yes"

    def to_database_entry(self):
        """
        Returns an approprriately formatted string for database storage

        Returns:
        string: correct format of the object for storage in tasks.txt
        """
        return f"{self.user}, {self.title}, {self.description}, {self.date_assigned}, {self.date_due}, {self.completed}\n"

    def reassign_user(self, new_user):
        """
        Changes the user associated with the task to the given user

        Paramaters:
        string: the user to whom the task is to be reassigned
        """
        self.user = new_user

    def change_due_date(self, new_date):
        """
        Changes the due date of the task to the given date

        Parameters:
        string: a date in the format dd/mm/yyyy
        """
        self.date_due = new_date

    def __eq__(self, other):
        if not isinstance(other, Task):
            return NotImplemented
        if (
            self.user == other.user
            and self.title == other.title
            and self.description == other.description
            and self.date_assigned == other.date_assigned
            and self.date_due == other.date_due
            and self.completed == other.completed
        ):
            return True
        else:
            return False

    def __hash__(self):
        return hash(
            (
                self.user,
                self.title,
                self.description,
                self.date_assigned,
                self.date_due,
                self.completed,
            )
        )


def login(user_name, password):
    """
    searches user.txt database for a user with the given username and returns the user if both are correct or an error code if one or more arguments do not match database

    Parameters:
    string: the target user name
    string: the corresponding password

    Returns:
    User: a user object with matching username and password
    or
    int: an error code, with 0 representing that the database has not been found,
         1 representing a user name that does not exist and 2 representing an incorrect password
    """

    users = []
    # Attempt to read user.txt and create a list of user objects from the data
    try:
        with open("user.txt", "r") as file:
            for line in file:
                raw_data = line.split(",")
                clean_data = [raw_string.strip() for raw_string in raw_data]
                new_username, new_password = clean_data
                # Check if user should be admin or user and append the appropriate object type
                if user_name == "admin":
                    users.append(Admin(new_username, new_password))
                else:
                    users.append(User(new_username, new_password))
    except FileNotFoundError:
        print("user.txt does not exist")
        return 0
    # Iterate through list of users and determine if a user with the given credentials exists
    for user in users:
        if user.user_name == user_name:
            # User exists and password is valid
            if user.password == password:
                return user
            # User exists but password is not valid
            else:
                return 2
    # User does not exist
    return 1


def get_usernames():
    """
    Retrieves all user names from users.txt and returns them in a list

    Returns:
    list: a list of user names

    """
    user_names = []
    # Read data from user.txt and append each name to user_names
    try:
        with open("user.txt", "r") as file:
            for line in file:
                raw_data = line.split(",")
                clean_data = [raw_string.strip() for raw_string in raw_data]
                new_username, new_password = clean_data
                user_names.append(new_username)
    except FileNotFoundError:
        print("user.txt does not exist")
    return user_names


def check_username(target_username):
    """
    Checks to see if a given username already exists in user.txt

    Parameters:
    string: The username to check

    Returns:
    boolean: whether the given username already exists
    or
    closes the program if required files do not exist
    """
    # Read user data from user.txt
    try:
        with open("user.txt", "r") as file:
            # Process data line by line and check for existence of target username
            for line in file:
                raw_data = line.split(",")
                user_name = raw_data[0]
                if user_name == target_username:
                    return True
    except FileNotFoundError:
        print("user file not accessible, please contact system Admin")
    return False


def reg_user(user_name, password):
    """
    Adds a new user record to user.txt using a given user name and password
    returns a boolean indicating if the operation was successful

    Parameters:
    string: new username
    string: new password

    Returns:
    boolean: whether or not operation was successful
    """
    # Write new username to user.txt
    try:
        with open("user.txt", "a") as file:
            file.write(f"\n{user_name}, {password}")
    except (IOError, OSError):
        print("Error writing to file, please contact system Admin.")
        return False
    return True


def get_tasks():
    """Retrieves task information from task.txt and creates a Task object for each task

    Returns:
    list: list of Task objects
    """
    task_list = []
    try:
        with open("tasks.txt", "r") as file:
            # Read tasks line by line, strip whitespace and then generate
            # a Task object to be added to the task list
            for line in file:
                raw_data = line.split(",")
                clean_data = [raw_string.strip() for raw_string in raw_data]
                username, title, description, date_assigned, date_due, completed = (
                    clean_data
                )
                task_list.append(
                    Task(
                        username, title, description, date_assigned, date_due, completed
                    )
                )
    except FileNotFoundError:
        print("tasks.txt not found, please contact system Admin")
    return task_list


def add_task(user, title, description, date_assigned, date_due):
    """
    Adds a new task to tasks.txt with the specified properties,
    updates task_total.txt and returns a boolean indicating success of operation

    Parameters:
    string: the user to whom the task is assigned
    string: title of the task
    string: task description
    string: date the task was assigned
    string: date the task is due

    Returns:
    boolean: whether or not the operation was successful
    """
    # Generate new task object, get current task list and append new task object to task list
    new_task = Task(user, title, description, date_assigned, date_due, "No")
    all_tasks = get_tasks()
    all_tasks.append(new_task)
    # Update task_total.txt
    increment_task_total(all_tasks)
    # Update tasks.txt
    return update_tasks(all_tasks)


def view_all():
    """
    Retrieves all tasks from tasks.txt and displays them in a user-friendly manner
    """
    # Populate task list from tasks.txt
    task_list = get_tasks()
    # Print user-friendly representations of tasks if any exist,
    # otherwise print an appropriate message
    if task_list:
        for task in task_list:
            print(task)
    else:
        print("No Tasks to Display")


def view_mine(active_user):
    """
    Retrieves tasks from task.txt and returns all tasks assigned
    to the active user or prints an appropriate error message

    Parameters:
    user object: the active user

    Returns:
    list: a list of task objects assigned to the active user
    """
    # Note: Recursive example implemented in menu, not in this function
    # Get all tasks from database, alerting user if there are no tasks
    task_list = get_tasks()
    if not task_list:
        print("No tasks found in database")
        return
    my_tasks = []
    # Iterate through task list and append tasks assigned to the active user to my_tasks
    for task in task_list:
        if task.user == active_user.user_name:
            my_tasks.append(task)
    # If the active user has tasks assigned, return them, if not print an appropriate message
    if my_tasks:
        return my_tasks

    else:
        print(f"No tasks for {active_user.user_name} found")


def update_tasks(task_list):
    """
    Overwrites tasks.txt with the contents of a given list of tasks and
    returns a boolean indicating the success of the operation

    Parameters:
    list: a list of task objects

    Returns:
    Boolean: whether the operation was successful
    """
    try:
        with open("tasks.txt", "w") as file:
            for task in task_list:
                new_line = task.to_database_entry()
                file.write(new_line)
            return True
    except (IOError, OSError):
        print("Error writing to file, please contact system Admin")
        return False


def mark_complete(target_task):
    """
    Marks the given task as complete and updates tasks.txt

    Parameters:
    Task object: the task to be marked as complete

    Returns:
    Boolean indicating whether the operation was successful
    """
    # Get all tasks
    all_tasks = get_tasks()
    target_index = all_tasks.index(target_task)
    # Modify target task
    target_task.mark_complete()
    # Replace matching task with modified task
    all_tasks[target_index] = target_task
    # Save changes to task database
    return update_tasks(all_tasks)


def reassign_task(target_task, new_user):
    """
    Reassigns the given task to the given user and updates users.txt

    Parameters:
    Task object: the task to be reassigned
    string: the user to whom the task is reassigned

    Returns:
    Boolean indicating whether the operation was successful
    """
    # Get all tasks
    all_tasks = get_tasks()
    target_index = all_tasks.index(target_task)
    # Modify target task
    target_task.reassign_user(new_user)
    # Replace matching task with modified task
    all_tasks[target_index] = target_task
    # Save changes to task database
    return update_tasks(all_tasks)


def edit_due_date(target_task, new_date):
    """
    changes the due date of a given task to a new date and updates users.txt

    Parameters:
    Task object: the task to be modified
    string: new date in format dd/mm/yyyy

    Returns:
    Boolean indicating whether the operation was successful
    """
    # Get all tasks
    all_tasks = get_tasks()
    target_index = all_tasks.index(target_task)
    # Modify target task
    target_task.change_due_date(new_date)
    # Replace matching task with modified task
    all_tasks[target_index] = target_task
    # Save changes to task database
    return update_tasks(all_tasks)


def delete_task(target_task):
    """
    Deletes the given task and updates users.txt

    Parameters:
    Task object: the task to be deleted

    Returns:
    Boolean indicating whether the operation was successful
    """
    # Get all tasks
    all_tasks = get_tasks()
    target_index = all_tasks.index(target_task)
    # Remove target task from task list
    del all_tasks[target_index]
    # Save changes to task database
    return update_tasks(all_tasks)


def get_valid_date():
    """
    Requests a date from the user in dd/mm/yy format and validates input
    as a valid date both syntatically and logically

    Returns:
    string: a string representation of the selected valid date
    """
    while True:
        # Request date input
        try:
            raw_date_due = input("Please input the due date in the format dd/mm/yyyy ")
            # Process date input string to a datetime object then extract
            # appropriately formatted string representation of that date
            date_due_object = datetime.strptime(raw_date_due, "%d/%m/%Y")
            date_due_string = date_due_object.strftime("%d %b %Y")
            # If the date is in the past it is considered invalid
            if date_due_object.date() < date.today():
                print("Given date has past, please input an upcoming date or today")
                continue
            break
        # If given date is not in a valid format a ValueError will
        # be raised and the loop will prompt again for a valid date
        except ValueError:
            print("Invalid date format, please try again")
    return date_due_string


def view_completed():
    """
    Retrieves and displays all completed tasks
    """
    # Get all tasks using get_task()
    task_list = get_tasks()
    # If task_list is empty
    if not task_list:
        print("No tasks found in database")
        return
    completed_tasks = []
    # Iterate through task list and append completed tasks to my_tasks
    for task in task_list:
        if task.completed == "Yes":
            completed_tasks.append(task)
    # If there are completed tasks print them out, if not display an appropriate message
    if completed_tasks:
        for task in completed_tasks:
            print(task)

    else:
        print("No completed tasks found")


def increment_task_total(task_list):
    """
    Increments the total number of tasks tracked by the system as stored in task_total.txt,
    resetting the total to the number of tasks currently tracked by the system if file is
    not found or incorrectly formatted

    Parameters:
    list: the current task list (for use if totals can't be retrieved)
    """
    # Attempt to open task_total.txt
    try:
        with open("task_total.txt", "r+") as file:
            # Read old task total
            current_total = int(file.readline())
            # Increment task total by one then write new task total to file
            current_total += 1
            file.seek(0)
            file.write(str(current_total))
            file.truncate()
    except (ValueError, FileNotFoundError):
        print("Error reading file totals, resetting totals")
        # If file does not exist or does not contain data in correct format
        # attempt to create file and use current number of tasks as new total
        try:
            with open("task_total.txt", "w") as file:
                file.write(str(len(task_list)))
                return
        except (IOError, OSError):
            print("error resetting file totals, please contact system admin")
            return


def get_task_total(task_list):
    """
    Reads and returns the all time number of tasks tracked by the system, or resets the
    all time total and returns the new total if file_total.txt is not found

    Parameters:
    list: the current list of tracked tasks

    Returns:
    int: the all time total number of tasks added and tracked by the task manager
    """
    # Attempt to open and read task_total.txt
    try:
        with open("task_total.txt", "r") as file:
            total_tasks = int(file.readline())
            return total_tasks
    # If unable to open file, a new file will be created and the total
    # set to the current number of tasks tracked by the system
    except (FileNotFoundError, ValueError):
        print("error reading file totals, resetting totals")
        with open("task_total.txt", "w") as file:
            file.write(str(len(task_list)))
            return len(task_list)


def is_overdue(task):
    """
    Checks to see if a given task is overdue as of today

    Parameters:
    task object: the task to be checked

    Returns:
    Boolean: whether or not the task is overdue
    """
    # Generate date object from due_date string from task object
    due_date_string = task.date_due
    due_datetime_object = datetime.strptime(due_date_string, "%d %b %Y")
    due_date_object = due_datetime_object.date()
    # Get todays date as a date object
    current_date = date.today()
    # Compare due date to current date
    if current_date > due_date_object:
        return True
    return False


def generate_reports():
    """
    Generates reports on task and user statistics and saves
    them in task_overview.txt and user_overview.txt respectively

    Returns:
    Boolean: indicates whether operation was successful

    """
    # Get task list and compile required data
    task_list = get_tasks()
    if not task_list:
        print("No currently tracked tasks. Unable to generate reports")
        return False
    all_time_total_tasks = get_task_total(task_list)
    current_total_tasks = len(task_list)
    completed_tasks = 0
    un_completed_tasks = 0
    overdue_tasks = 0
    for task in task_list:
        if task.completed == "Yes":
            completed_tasks += 1
        else:
            un_completed_tasks += 1
            if is_overdue(task):
                overdue_tasks += 1
    # Calculate percentages
    percentage_incomplete = round((un_completed_tasks / current_total_tasks * 100), 2)
    percentage_overdue = round((overdue_tasks / current_total_tasks * 100), 2)
    # Create Database String
    task_database_string = f"{all_time_total_tasks}, {current_total_tasks}, {completed_tasks}, {un_completed_tasks}, {overdue_tasks}, {percentage_incomplete}, {percentage_overdue}"
    # Save database string to task_overview.txt
    try:
        with open("task_overview.txt", "w") as file:
            file.write(task_database_string)
    except (IOError, OSError):
        print("Unable to write to task_overview.txt")
        return False

    user_name_list = get_usernames()
    user_data_list = []
    user_stats_list = []
    if not user_name_list:
        print("No users found on system, unable to generate reports")
        return False
    # Record total number of users
    user_data_list.append(len(user_name_list))
    # Iterate through users checking each task against each user and collecting required data
    for user_name in user_name_list:
        tasks_assigned = 0
        tasks_completed = 0
        tasks_overdue = 0
        for task in task_list:
            if task.user == user_name:
                tasks_assigned += 1
                if task.completed == "Yes":
                    tasks_completed += 1
                elif is_overdue(task):
                    tasks_overdue += 1
        # Calculate percentages
        percentage_of_total_tasks = round(
            (tasks_assigned / current_total_tasks * 100), 2
        )
        # If no tasks assigned to user give N/A values rather than attempting to divide by 0
        if tasks_assigned == 0:
            percentage_completed = "N/A"
            percentage_to_complete = "N/A"
            percentage_late = "N/A"
        else:
            percentage_completed = round((tasks_completed / tasks_assigned * 100), 2)
            percentage_to_complete = round(
                ((tasks_assigned - tasks_completed) / tasks_assigned * 100), 2
            )
            percentage_late = round((tasks_overdue / tasks_assigned * 100), 2)
        user_stats_list.append(
            [
                user_name,
                tasks_assigned,
                percentage_of_total_tasks,
                percentage_completed,
                percentage_to_complete,
                percentage_late,
            ]
        )
    user_data_list.append(user_stats_list)
    # Generate a string representation of the data to store in user_overview.txt
    user_database_string = str(user_data_list)
    # Write database string to user_overview.txt
    try:
        with open("user_overview.txt", "w") as file:
            file.write(user_database_string)
    except (IOError, OSError):
        print("Unable to write to user_overview.txt")
        return False
    return True


def get_reports():
    """
    Reads data from task_overview.txt and user_overview.txt

    Returns:
    string: raw data from task_overview.txt
    string: raw data from user_overview.txt
    """
    # Attempt to read task_overview.txt and user_overview.txt,
    # displaying an appropriate error message if unsuccessful
    try:
        with open("task_overview.txt", "r") as file:
            raw_task_string = file.readline()
        with open("user_overview.txt", "r") as file:
            raw_user_string = file.readline()
    except FileNotFoundError:
        print("Error reading statistics files")
        return
    # Return data if successful
    return raw_task_string, raw_user_string


def display_reports():
    """
    Processes raw data from get_reports and prints data sets in a user-friendly format
    """
    # Get raw database entries from get_reports()
    raw_task_string, raw_user_string = get_reports()
    # Clean and process task data
    raw_task_data = raw_task_string.split(",")
    clean_task_data = [raw_string.strip() for raw_string in raw_task_data]
    (
        all_time_total_tasks,
        current_total_tasks,
        completed_tasks,
        uncompleted_tasks,
        overdue_tasks,
        percentage_incomplete,
        percentage_overdue,
    ) = clean_task_data
    # Process user data
    user_data = ast.literal_eval(raw_user_string)
    # First entry in user_data list is the total number of users
    user_total = user_data[0]
    # Second entry in user_data list is a list of user statistics
    user_stats_list = user_data[1]
    user_stats_headers = [
        "User Name",
        "Tasks Assigned",
        "Percentage of All Tasks Assigned",
        "Percentage Completed",
        "Percentage Incomplete",
        "Percentage Overdue",
    ]
    # Display reports
    # Task report
    print(
        f"""---TASK SUMMARY---
Tasks tracked by system (all time): {all_time_total_tasks}
Currently tracked tasks: {current_total_tasks}
Completed tasks: {completed_tasks}
Incomplete tasks: {uncompleted_tasks}
Overdue tasks: {overdue_tasks}
Percentage incomplete tasks: {percentage_incomplete}%
Percentage overdue tasks: {percentage_overdue}%
"""
    )
    # User report
    print(
        f"""---USER REPORT---
          Total number of users: {user_total}
{tabulate(user_stats_list,user_stats_headers)}"""
    )


def get_valid_task_number(valid_range):
    """
    Recursively prompts user to enter an integer within the valid range 
    or -1 and returns the valid integer once inputted

    Parameters:
    list: a list of valid integer values

    Returns:
    int: a valid integer
    """
    try:
        int_selected = int(
            input("Select a task by number or input -1 to return to main menu ")
        )
        if (int_selected in valid_range) or (int_selected == -1):
            return int_selected
        else:
            print("Invalid selection, please try again")
            return get_valid_task_number(valid_range)
    except ValueError:
        print("Invalid selection, please try again")
        return get_valid_task_number(valid_range)


logging_in = True
active_user = None

while True:
    # Login loop
    while logging_in:
        print("Please enter a username and password")
        user_name = input("Username: ")
        password = input("Password: ")
        # Validate login credentials
        login_result = login(user_name, password)
        if isinstance(
            login_result, User
        ):  # If login returns a User object break from the loop and 
            # assign that object to active_user for later use
            print(f"login successful! Welcome {login_result.user_name}")
            logging_in = False
            active_user = login_result
        # If login does not return a user object print a message appropriate to the returned error code
        elif login_result == 0:
            print("Required files not found, please contact system admin")
        elif login_result == 1:
            print(f"User: {user_name} not found, please try again.")
        else:
            print("Invalid password, please try again")

    # Check if user is admin and present appropriate menu
    # User is admin
    if active_user.isAdmin():
        menu = input(
            """---MAIN MENU---
Select one of the following options:
r - register a user
a - add task
va - view all tasks
vm - view my tasks
vc - view completed tasks
del - delete tasks
ds - display statistics
gr - generate reports

e - exit
: """
        ).lower()
    else:
        # User is not admin
        menu = input(
            """---MAIN MENU---
    Select one of the following options:
    a - add task
    va - view all tasks
    vm - view my tasks
    e - exit
    : """
        ).lower()

    if menu == "r" and active_user.isAdmin():
        print("--REGISTER NEW USER--")
        while True:
            # Get new user name from user
            new_user_name = input("Please input desired username: ")
            # Ensure new name will not break database
            if "," in new_user_name:
                print(
                    "User name cannot contain commas (,) please input valid user name"
                )
                continue
            # Check if name already exists
            name_exists = check_username(new_user_name)
            # If name exists prompt for a unique user name until one is provided
            if name_exists:
                print(
                    f"User: {new_user_name} already exists, please select a unique username."
                )
                continue
            # Prompt user for password and confirm password, checking that both match
            new_password = input("Please input password: ")
            # Ensure password will not break database
            if "," in new_password:
                print("Password cannot contain comma (,), please enter valid password")
                continue
            confirm_password = input("Confirm password: ")
            if new_password != confirm_password:
                print("Passwords do not match, please enter matching passwords")
                continue
            # Add user to user.txt
            user_added = reg_user(new_user_name, new_password)
            if user_added:
                print(f"User {new_user_name} added successfully!")
            # If user has not been successfully added 
            # reg_user will print an approprite error message
            else:
                print(
                    f"Error adding User {new_user_name} to database, Please contact system Admin"
                )
            break

    elif menu == "a":
        print("--ADD NEW TASK--")
        # Request user name, checking that user exists and prompting for valid input if it does not
        while True:
            user = input("Please input user name for assigning new task")
            # No need to check for commas as users in the database will not contain commas
            user_exists = check_username(user)
            if user_exists:
                break
            else:
                print(f"Username {user} does not exist, please enter a valid user")
        # Request further information, ensuring that none of the given inputs will break the 
        # database
        while True:
            title = input("Please input task title ")
            if "," in title:
                print("Inputs cannot contain comma (,), please enter a valid input")
                continue
            break
        while True:
            description = input("Please input task description ")
            if "," in description:
                print("Inputs cannot contain comma (,), please enter a valid input")
                continue
            break
        date_assigned = date.today().strftime("%d %b %Y")
        # Request due date, checking for a valid date ie: one that is in the correct 
        # format and is either todays date or a future date using get_valid_date
        date_due_string = get_valid_date()
        # Add task to database and print a message indicating success or failure
        task_added = add_task(user, title, description, date_assigned, date_due_string)
        if task_added:
            print(f"Task {title} for user {user} added successfully")
        else:
            print(f"Error while adding task {title} for user {user}")

    elif menu == "va":
        print("--VIEW ALL TASKS--")
        view_all()

    elif menu == "vm":

        while True:
            print("--My Tasks--")
            # Call view_mine to retrieve all tasks assigned to the active user
            my_tasks = view_mine(active_user)
            # If my_tasks contains tasks present allow user to select a task or go back
            if my_tasks:
                for index, task in enumerate(my_tasks):
                    print(f"Task: {index}: {task}")
                # Recursive function to obtain a valid list index or -1
                selection_number = get_valid_task_number(range(len(my_tasks)))
                if selection_number == -1:
                    break
                target_task = my_tasks[selection_number]
                print(f"Selected Task: {target_task}")
                # Task editing menu loop
                while True:
                    print("--TASK EDIT MENU--")
                    # Get user input
                    try:
                        selection_number = int(
                            input(
                                "Input 1 to mark task as complete, 2 to edit task or -1 to return to task list "
                            )
                        )
                        # If user selects mark complete, check that task is not already completed and
                        # update the task, printing appropriate messages for either case
                        if selection_number == 1:
                            if target_task.completed == "Yes":
                                print("Task already completed! Returning to task list")
                                break
                            task_updated = mark_complete(target_task)
                            if task_updated:
                                print(
                                    f"Task: {target_task.title} marked as complete, returning to task list"
                                )
                            else:
                                print(
                                    f"error marking task: {target_task.title} as complete, returning to task list"
                                )
                            break
                        # If user selects edit task, first check if the task has been marked as complete, 
                        # in which case it cannot be edited
                        elif selection_number == 2:
                            if target_task.completed == "Yes":
                                print(
                                    "Cannot edit completed task, returning to task list"
                                )
                            else:
                                # Task editing sub-menu loop
                                while True:
                                    try:
                                        sub_menu = int(
                                            input(
                                                "Input 1 to edit assigned user, 2 to edit due date or -1 to go back "
                                            )
                                        )
                                        # Edit assigned user
                                        if sub_menu == 1:
                                            # New username input loop
                                            while True:
                                                new_user = input(
                                                    "Please input the username to wish to reasign the task to "
                                                )
                                                # Check that given user exists in the database
                                                user_exists = check_username(new_user)
                                                if user_exists:
                                                    break
                                                else:
                                                    print(
                                                        f"Username {new_user} does not exist, please enter a valid user"
                                                    )
                                            # Check that given user is not already assigned to the task
                                            if new_user == target_task.user:
                                                print(
                                                    f"User: {new_user} already assigned to task: {target_task.title}. Returning to task options"
                                                )
                                                continue
                                            # Reassign task by calling reassign_task() to alter the user attribute of the target task object
                                            task_updated = reassign_task(
                                                target_task, new_user
                                            )
                                            if task_updated:
                                                print(
                                                    f"User: {new_user} assigned to task: {target_task.title}. Returning to task options"
                                                )
                                            else:
                                                print(
                                                    f"Failed to assign User: {new_user} to task: {target_task.title}. Returning to task options"
                                                )
                                        # User chooses to change the due date of the selected task
                                        elif sub_menu == 2:
                                            print(
                                                f"Changing due date on task {target_task.title}"
                                            )
                                            # Get input from user and validate both format and logic of the date
                                            new_date = get_valid_date()
                                            # Update the target task with the new date
                                            task_updated = edit_due_date(
                                                target_task, new_date
                                            )
                                            if task_updated:
                                                print(
                                                    f"Due date on task {target_task.title} is now {new_date}. Returning to task options"
                                                )
                                            else:
                                                print(
                                                    f"Failed to assign due date: {new_date} to task: {target_task.title}. Returning to options"
                                                )
                                        elif sub_menu == -1:
                                            break
                                        else:
                                            print("Invalid input, please try again")
                                            continue
                                    except ValueError:
                                        print("Invalid input, please try again")
                                        continue

                            break
                        elif selection_number == -1:
                            break
                        else:
                            print("Invalid input, please try again")
                            continue
                    except ValueError:
                        print("Invalid input, please try again")
                        continue
            else:
                break
    elif menu == "vc" and active_user.isAdmin():
        print("--COMPLETED TASKS--")
        # Display completed tasks with associated function
        view_completed()

    elif menu == "del" and active_user.isAdmin():
        while True:
            print("--DELETE MENU--")
            task_list = get_tasks()
            # If task_list contains any tasks, print them along with their index values 
            # for later selection, else print an appropriate message
            if task_list:
                for index, task in enumerate(task_list):
                    print(f"Task No: {index} {task}")
            else:
                print("Error retrieving tasks")
                continue
            # Query user for their selection or -1 to return to main menu
            try:
                task_selected = int(
                    input(
                        "Please input a task number for deletion or -1 to return to main menu "
                    )
                )
                if task_selected == -1:
                    break
                # Get selected task
                target_task = task_list[task_selected]
                print("Task selected for deletion: ")
                print(target_task)
                while True:
                    # Ask user to confirm deletion of selected task
                    print("--CONFIRM DELETE--")
                    confirm_delete = input(
                        "Are you sure you wish to delete this task? y/n"
                    ).lower()
                    # Perform the appropriate action depending on user input and display a corresponding message
                    if confirm_delete == "y" or confirm_delete == "":
                        task_deleted = delete_task(target_task)
                        if task_deleted:
                            print(
                                f"Task: {target_task.title} successfully deleted. Returning to delete menu"
                            )
                            break
                        else:
                            print(
                                f"Task: {target_task.title} unable to be deleted. Returning to delete menu"
                            )
                            break
                    elif confirm_delete == "n":
                        print("Deletion cancelled, returning to Delete menu")
                        break
                    else:
                        print("Invalid input, please try again")
                        continue
            # Any user selection that is not an integer or an integer outside of the
            # range of the list will prompt them to re-select
            except (ValueError, IndexError):
                print("Invalid selection, please try again")
                continue

    elif menu == "gr" and active_user.isAdmin():
        print("--GENERATING REPORTS--")
        # Generate reports with generate_reports() and check if successful. 
        reports_generated = generate_reports()
        # Print appropriate message
        if reports_generated:
            print("Reports generated successfully!")
        else:
            print("Error generating reports, please contact system Admin")

    elif menu == "ds" and active_user.isAdmin():
        print("--DISPLAY STATISTICS--")
        # Check that report files exist, if not generate them then display
        if not os.path.exists("user_overview.txt") and not os.path.exists(
            "task_overview.txt"
        ):
            print("Stats not found, generating new reports")
            reports_generated = generate_reports()
            if reports_generated:
                print("Reports successfully generated, displaying: ")
                display_reports()
            else:
                print("Error generating reports, please contact system Admin")
        # If reports already exist, display them
        else:
            display_reports()

    elif menu == "e":
        print("Goodbye!!!")
        exit()

    else:
        print("You have entered an invalid input. Please try again")
