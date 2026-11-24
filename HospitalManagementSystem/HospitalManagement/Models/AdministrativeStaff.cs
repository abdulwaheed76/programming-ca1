namespace HospitalManagement.Models;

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
        base.DisplayInformation();
        Console.WriteLine("Staff Type: Administrative Staff");
        Console.WriteLine($"Job Title: {JobTitle}");
    }
}