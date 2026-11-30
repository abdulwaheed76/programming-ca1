using StudentRecordsDictionary.Data;
using StudentRecordsDictionary.Models;

// The repository creates and stores the 20 student records.
StudentRepository repository = new();
bool isRunning = true;

// Keep asking for a Student ID until the user enters 0.
while (isRunning)
{
    DisplayMenu(repository.Count);
    string? input = Console.ReadLine()?.Trim();

    if (input is null or "0")
    {
        isRunning = false;
        Console.WriteLine("Exiting the application.");
        continue;
    }

    if (input.Equals("list", StringComparison.OrdinalIgnoreCase))
    {
        DisplayStudentIds(repository.GetStudentIds());
        continue;
    }

    // Make sure the entered ID is a positive number.
    if (!int.TryParse(input, out int studentId) || studentId <= 0)
    {
        Console.WriteLine("Invalid Student ID. Enter a positive number.");
        continue;
    }

    Student? student = repository.FindById(studentId);

    if (student is null)
    {
        Console.WriteLine($"No student was found with ID {studentId}.");
        continue;
    }

    DisplayStudent(student);
}

static void DisplayMenu(int studentCount)
{
    Console.WriteLine();
    Console.WriteLine("============================================================");
    Console.WriteLine("STUDENT RECORD LOOKUP");
    Console.WriteLine("============================================================");
    Console.WriteLine($"There are {studentCount} student records available.");
    Console.WriteLine("Enter a Student ID to view the record.");
    Console.WriteLine("Type 'list' to show all available IDs or 0 to exit.");
    Console.Write("Selection: ");
}

static void DisplayStudent(Student student)
{
    Console.WriteLine();
    Console.WriteLine("============================================================");
    Console.WriteLine($"Student ID:   {student.StudentId}");
    Console.WriteLine($"Student Name: {student.StudentName}");
    Console.WriteLine("============================================================");
    Console.WriteLine($"{"No.",-5}{"Module",-28}{"Marks",8}{"Grade",9}");
    Console.WriteLine("------------------------------------------------------------");

    // Print all five module results for this student.
    for (int index = 0; index < student.ModuleResults.Count; index++)
    {
        ModuleResult result = student.ModuleResults[index];
        Console.WriteLine(
            $"{index + 1,-5}{result.ModuleName,-28}{result.Marks,8}{result.Grade,9}");
    }

    Console.WriteLine("============================================================");
}

static void DisplayStudentIds(IEnumerable<int> studentIds)
{
    Console.WriteLine();
    Console.WriteLine("Available Student IDs:");
    Console.WriteLine(string.Join(", ", studentIds));
}
