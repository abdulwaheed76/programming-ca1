namespace StudentRecordsDictionary.Models;

public sealed class Student
{
    public int StudentId { get; }
    public string StudentName { get; }
    public IReadOnlyList<ModuleResult> ModuleResults { get; }

    public Student(
        int studentId,
        string studentName,
        IEnumerable<ModuleResult> moduleResults)
    {
        if (studentId <= 0)
        {
            throw new ArgumentOutOfRangeException(
                nameof(studentId),
                "Student ID must be a positive number.");
        }

        ArgumentException.ThrowIfNullOrWhiteSpace(studentName);
        ArgumentNullException.ThrowIfNull(moduleResults);

        List<ModuleResult> results = moduleResults.ToList();

        // The question requires exactly five modules for each student.
        if (results.Count != 5)
        {
            throw new ArgumentException(
                "Each student must have results for exactly five modules.",
                nameof(moduleResults));
        }

        StudentId = studentId;
        StudentName = studentName.Trim();
        // Make the result list read-only after the Student is created.
        ModuleResults = results.AsReadOnly();
    }
}
