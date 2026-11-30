namespace StudentRecordsDictionary.Models;

public sealed class ModuleResult
{
    public string ModuleName { get; }
    public int Marks { get; }
    // The grade is calculated from the mark whenever it is requested.
    public string Grade => CalculateGrade(Marks);

    public ModuleResult(string moduleName, int marks)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(moduleName);

        if (marks is < 0 or > 100)
        {
            throw new ArgumentOutOfRangeException(
                nameof(marks),
                "Marks must be between 0 and 100.");
        }

        ModuleName = moduleName.Trim();
        Marks = marks;
    }

    private static string CalculateGrade(int marks)
    {
        // Check the highest grade first and work down to a fail grade.
        return marks switch
        {
            >= 80 => "A",
            >= 70 => "B+",
            >= 65 => "B",
            >= 55 => "C",
            >= 50 => "D",
            _ => "F"
        };
    }
}
