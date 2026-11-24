namespace HospitalManagement.Models;

public abstract class Staff
{
  public string Name { get; private set; }
  public string StaffId { get; private set; }
  public string Department { get; private set; }
  protected Staff(string name, string staffId, string department)
  {
    Name = name;
    StaffId = staffId;
    Department = department;
  }

  public abstract void PerformDuties();

  public virtual void DisplayInformation()
  {
    Console.WriteLine($"Name: {Name}");
    Console.WriteLine($"Staff ID: {StaffId}");
    Console.WriteLine($"Department: {Department}");
  }
}

