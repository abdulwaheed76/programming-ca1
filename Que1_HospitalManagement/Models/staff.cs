namespace HospitalManagement.Models;

// This base class contains the information shared by every staff type.
public abstract class Staff
{
  // Private setters stop other classes from changing these values directly.
  public string Name { get; private set; }
  public string StaffId { get; private set; }
  public string Department { get; private set; }

  protected Staff(string name, string staffId, string department)
  {
    ArgumentException.ThrowIfNullOrWhiteSpace(name);
    ArgumentException.ThrowIfNullOrWhiteSpace(staffId);
    ArgumentException.ThrowIfNullOrWhiteSpace(department);

    Name = name.Trim();
    StaffId = staffId.Trim();
    Department = department.Trim();
  }

  // Every child class must provide its own version of this method.
  public abstract void PerformDuties();

  // Child classes can reuse or add to this common display method.
  public virtual void DisplayInformation()
  {
    Console.WriteLine($"Name: {Name}");
    Console.WriteLine($"Staff ID: {StaffId}");
    Console.WriteLine($"Department: {Department}");
  }
}

