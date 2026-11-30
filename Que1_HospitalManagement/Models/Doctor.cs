namespace HospitalManagement.Models;

// Doctor inherits the common properties and methods from Staff.
public class Doctor : Staff
{
  public string Specialization { get; private set; }

  public Doctor(string name, string staffId, string department, string specialization)
      : base(name, staffId, department)
  {
    Specialization = specialization;
  }

  public override void PerformDuties()
  {
    Console.WriteLine($"{Name} is performing medical duties in the {Department} department.");
  }

  public override void DisplayInformation()
  {
    // Show the common staff details before the Doctor-specific details.
    base.DisplayInformation();
    Console.WriteLine("Staff Type: Doctor");
    Console.WriteLine($"Specialization: {Specialization}");
  }
}
