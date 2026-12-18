# Lab 4: DynamoDB Student Manager

A student records system on DynamoDB: create the table, add students without duplicates, read, update, delete, search.

Instructions: [`04_Lab4_DynamoDB_Student_Manager.md`](04_Lab4_DynamoDB_Student_Manager.md)

The table is named `hamza_Students` (key: `student_id`, on-demand billing).

## Menu (`main.py`)

| Option | Action | Script |
|---|---|---|
| 1 | Add a student (refuses duplicates with a `ConditionExpression`) | `add_student.py` |
| 2 | Get a student by key | `get_student.py` |
| 3 | Update one attribute | `update_student.py` |
| 4 | Delete a student | `delete_student.py` |
| 5 | List all students | `list_students.py` |
| 6 | Search (Scan with a filter) | `search_students.py` |
| 7 | Query demo (reads one partition only) | `query_demo.py` |
| 8 | Create the table and wait until it is ACTIVE | `create_table.py` |
| 9 | Delete the table | `delete_table.py` |
| 0 | Exit | |

## Run

```bash
python main.py       # start with option 8 if the table does not exist yet
```

## Notes

- Numbers must be `Decimal`, never `float`.
- `Query` goes straight to one partition. `Scan` reads the whole table and filters afterwards.

## Cleanup

Use option 9 to delete the table when you are done.
