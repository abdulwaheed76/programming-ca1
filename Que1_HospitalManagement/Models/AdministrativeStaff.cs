namespace HospitalManagement.Models;

// AdministrativeStaff inherits the common properties and methods from Staff.
public class AdministrativeStaff : Staff
{
    public string JobTitle { get; private set; }

    public AdministrativeStaff(
        string name,
        string staffId,
        string department,
        string jobTitle)
        : base(name, staffId, department)
    {
        JobTitle = jobTitle;
    }

    public override void PerformDuties()
    {
        Console.WriteLine($"{Name} is performing administrative duties.");
    }

    public override void DisplayInformation()
    {
        // Show the common details before the administrative details.
        base.DisplayInformation();
        Console.WriteLine("Staff Type: Administrative Staff");
        Console.WriteLine($"Job Title: {JobTitle}");
    }
}
