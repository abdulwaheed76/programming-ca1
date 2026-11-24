namespace HospitalManagement.Models;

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
    base.DisplayInformation();
    Console.WriteLine("Staff Type: Nurse");
    Console.WriteLine($"Shift: {Shift}");
  }
}