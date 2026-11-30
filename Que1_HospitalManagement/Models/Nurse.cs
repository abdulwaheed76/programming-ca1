namespace HospitalManagement.Models;

// Nurse inherits the common properties and methods from Staff.
public class Nurse : Staff
{
  public string Shift { get; private set; }

  public Nurse(string name, string staffId, string department, string shift)
      : base(name, staffId, department)
  {
    Shift = shift;
  }

  public override void PerformDuties()
  {
    Console.WriteLine($"{Name} is performing nursing duties in the {Department} department during the {Shift} shift.");
  }

  public override void DisplayInformation()
  {
    // Show the common staff details before the Nurse-specific details.
    base.DisplayInformation();
    Console.WriteLine("Staff Type: Nurse");
    Console.WriteLine($"Shift: {Shift}");
  }
}
