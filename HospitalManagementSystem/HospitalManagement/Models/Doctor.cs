namespace HospitalManagement.Models;

public class Doctor : Staff
{
  public string Specilization { get; private set; }

  public Doctor(string name, string staffId, string department, string specialization)
      : base(name, staffId, department)
  {
    Specilization = specialization;
  }

  public override void PerformDuties()
  {
    Console.WriteLine($"{Name} is performing medical duties in the {Department} department.");
  }

  public override void DisplayInformation()
  {
    base.DisplayInformation();
    Console.WriteLine("Staff Type: Doctor");
    Console.WriteLine($"Specialization: {Specilization}");
  }
}