using HospitalManagement.Models;
using HospitalManagement.Services;

// This object keeps all staff records while the program is running.
StaffManager staffManager = new();
bool isRunning = true;

// Keep showing the menu until the user chooses option 0.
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

    switch (choice?.Trim())
    {
        case "1":
            AddDoctor(staffManager);
            break;

        case "2":
            AddNurse(staffManager);
            break;

        case "3":
            AddAdministrativeStaff(staffManager);
            break;

        case "4":
            DisplayAllStaff(staffManager);
            break;

        case "5":
            SearchStaff(staffManager);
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
    Console.WriteLine("Type /back at any prompt to return to the main menu.");

    // Stop and return to the menu if the user types /back in any field.
    if (!TryReadRequiredInput("Name: ", out string name) ||
        !TryReadRequiredInput("Staff ID: ", out string staffId) ||
        !TryReadRequiredInput("Department: ", out string department) ||
        !TryReadRequiredInput("Specialization: ", out string specialization))
    {
        Console.WriteLine("Adding Doctor cancelled.");
        return;
    }

    Doctor doctor = new(name, staffId, department, specialization);
    DisplayAddResult(staffManager.AddStaff(doctor), "Doctor", staffId);
}

static void AddNurse(StaffManager staffManager)
{
    Console.WriteLine();
    Console.WriteLine("--- Add Nurse ---");
    Console.WriteLine("Type /back at any prompt to return to the main menu.");

    if (!TryReadRequiredInput("Name: ", out string name) ||
        !TryReadRequiredInput("Staff ID: ", out string staffId) ||
        !TryReadRequiredInput("Department: ", out string department) ||
        !TryReadRequiredInput("Shift: ", out string shift))
    {
        Console.WriteLine("Adding Nurse cancelled.");
        return;
    }

    Nurse nurse = new(name, staffId, department, shift);
    DisplayAddResult(staffManager.AddStaff(nurse), "Nurse", staffId);
}

static void AddAdministrativeStaff(StaffManager staffManager)
{
    Console.WriteLine();
    Console.WriteLine("--- Add Administrative Staff ---");
    Console.WriteLine("Type /back at any prompt to return to the main menu.");

    if (!TryReadRequiredInput("Name: ", out string name) ||
        !TryReadRequiredInput("Staff ID: ", out string staffId) ||
        !TryReadRequiredInput("Department: ", out string department) ||
        !TryReadRequiredInput("Job Title: ", out string jobTitle))
    {
        Console.WriteLine("Adding Administrative Staff cancelled.");
        return;
    }

    AdministrativeStaff administrativeStaff =
        new(name, staffId, department, jobTitle);

    DisplayAddResult(
        staffManager.AddStaff(administrativeStaff),
        "Administrative staff member",
        staffId);
}

static void DisplayAddResult(bool wasAdded, string staffType, string staffId)
{
    if (wasAdded)
    {
        Console.WriteLine($"{staffType} added successfully.");
        return;
    }

    Console.WriteLine($"A staff member with ID '{staffId}' already exists.");
}

static void DisplayAllStaff(StaffManager staffManager)
{
    IReadOnlyList<Staff> staffMembers = staffManager.GetAllStaff();

    Console.WriteLine();
    Console.WriteLine("--- All Staff ---");

    if (staffMembers.Count == 0)
    {
        Console.WriteLine("No staff members have been added.");
        return;
    }

    // C# calls the correct Doctor, Nurse or Administrative Staff method here.
    foreach (Staff staff in staffMembers)
    {
        Console.WriteLine("----------------------------------------");
        staff.DisplayInformation();
        staff.PerformDuties();
    }

    Console.WriteLine("----------------------------------------");
}

static void SearchStaff(StaffManager staffManager)
{
    Console.WriteLine();
    Console.WriteLine("--- Search Staff ---");
    Console.WriteLine("Type /back to return to the main menu.");

    if (!TryReadRequiredInput("Enter Staff ID: ", out string staffId))
    {
        Console.WriteLine("Search cancelled.");
        return;
    }

    if (!staffManager.SearchStaff(staffId))
    {
        Console.WriteLine($"No staff member was found with ID '{staffId}'.");
        return;
    }

    Staff? staff = staffManager.FindStaff(staffId);

    Console.WriteLine("Staff member found:");
    Console.WriteLine("----------------------------------------");
    staff?.DisplayInformation();
    staff?.PerformDuties();
    Console.WriteLine("----------------------------------------");
}

static bool TryReadRequiredInput(string message, out string value)
{
    // Keep asking until the user enters a value or types /back.
    while (true)
    {
        Console.Write(message);
        string? input = Console.ReadLine();

        if (input is null ||
            input.Trim().Equals("/back", StringComparison.OrdinalIgnoreCase))
        {
            value = string.Empty;
            return false;
        }

        if (!string.IsNullOrWhiteSpace(input))
        {
            value = input.Trim();
            return true;
        }

        Console.WriteLine("This value is required. Please try again.");
    }
}
