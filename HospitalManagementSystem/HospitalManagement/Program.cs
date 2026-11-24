using HospitalManagement.Models;
using HospitalManagement.Services;

StaffManager staffManager = new();
bool isRunning = true;

while (isRunning)
{
    Console.WriteLine();
    Console.WriteLine("========================================");
    Console.WriteLine("STAFF MANAGEMENT");
    Console.WriteLine("========================================");
    Console.WriteLine("1. Add Doctor");
    Console.WriteLine("2. Add Nurse");
    Console.WriteLine("3. Add Administrative Staff");
    Console.WriteLine("4. Display All Staff");
    Console.WriteLine("5. Search Staff");
    Console.WriteLine("0. Exit");
    Console.WriteLine("========================================");
    Console.Write("Select an option: ");

    string? choice = Console.ReadLine();

    switch (choice)
    {
        case "1":
            AddDoctor(staffManager);
            break;

        case "2":
            Console.WriteLine("Add Nurse selected.");
            break;

        case "3":
            Console.WriteLine("Add Administrative Staff selected.");
            break;

        case "4":
            Console.WriteLine("Display All Staff selected.");
            break;

        case "5":
            Console.WriteLine("Search Staff selected.");
            break;

        case "0":
            isRunning = false;
            Console.WriteLine("Exiting the application.");
            break;

        default:
            Console.WriteLine("Invalid option. Please select 0 to 5.");
            break;
    }
}

static void AddDoctor(StaffManager staffManager)
{
    Console.WriteLine();
    Console.WriteLine("--- Add Doctor ---");

    string name = ReadRequiredInput("Name: ");
    string staffId = ReadRequiredInput("Staff ID: ");
    string department = ReadRequiredInput("Department: ");
    string specialization = ReadRequiredInput("Specialization: ");

    Doctor doctor = new(name, staffId, department, specialization);
    staffManager.AddStaff(doctor);

    Console.WriteLine("Doctor added successfully.");
}

static string ReadRequiredInput(string message)
{
    while (true)
    {
        Console.Write(message);
        string? input = Console.ReadLine();

        if (!string.IsNullOrWhiteSpace(input))
        {
            return input.Trim();
        }

        Console.WriteLine("This value is required. Please try again.");
    }
}
