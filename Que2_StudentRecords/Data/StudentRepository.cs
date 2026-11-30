using StudentRecordsDictionary.Models;

namespace StudentRecordsDictionary.Data;

public sealed class StudentRepository
{
    // The Student ID is the dictionary key, so records can be found quickly.
    private readonly Dictionary<int, Student> _students = CreateStudents();

    public int Count => _students.Count;

    public Student? FindById(int studentId)
    {
        // TryGetValue returns the matching student without searching every item.
        _students.TryGetValue(studentId, out Student? student);
        return student;
    }

    public IEnumerable<int> GetStudentIds()
    {
        return _students.Keys.OrderBy(studentId => studentId);
    }

    private static Dictionary<int, Student> CreateStudents()
    {
        // These are the 20 records required by the question.
        Student[] students =
        [
            CreateStudent(20001010, "Charles Severance", 70, 65, 55, 72, 68),
            CreateStudent(20001011, "Ada Lovelace", 88, 76, 69, 82, 91),
            CreateStudent(20001012, "Alan Turing", 92, 84, 77, 73, 89),
            CreateStudent(20001013, "Grace Hopper", 81, 79, 74, 86, 83),
            CreateStudent(20001014, "Katherine Johnson", 90, 87, 80, 78, 92),
            CreateStudent(20001015, "Tim Berners-Lee", 75, 71, 68, 94, 80),
            CreateStudent(20001016, "Margaret Hamilton", 89, 82, 76, 85, 93),
            CreateStudent(20001017, "Donald Knuth", 95, 91, 84, 79, 90),
            CreateStudent(20001018, "Barbara Liskov", 87, 88, 75, 81, 86),
            CreateStudent(20001019, "Edsger Dijkstra", 93, 89, 83, 77, 91),
            CreateStudent(20001020, "James Gosling", 84, 73, 66, 88, 79),
            CreateStudent(20001021, "Guido van Rossum", 86, 70, 64, 90, 82),
            CreateStudent(20001022, "Linus Torvalds", 91, 78, 87, 74, 88),
            CreateStudent(20001023, "Brendan Eich", 79, 69, 61, 92, 75),
            CreateStudent(20001024, "Ken Thompson", 90, 83, 85, 76, 87),
            CreateStudent(20001025, "Dennis Ritchie", 94, 80, 82, 71, 89),
            CreateStudent(20001026, "Radia Perlman", 82, 77, 96, 70, 84),
            CreateStudent(20001027, "Hedy Lamarr", 73, 68, 79, 66, 76),
            CreateStudent(20001028, "John McCarthy", 88, 85, 72, 80, 90),
            CreateStudent(20001029, "Frances Allen", 85, 81, 78, 83, 88)
        ];

        // Convert the array into a dictionary using Student ID as the key.
        return students.ToDictionary(student => student.StudentId);
    }

    private static Student CreateStudent(
        int studentId,
        string studentName,
        int advancedProgramming,
        int advancedDatabases,
        int networkingAndSecurity,
        int webDevelopment,
        int softwareEngineering)
    {
        // All students use the same five module names but have different marks.
        ModuleResult[] results =
        [
            new("Advanced Programming", advancedProgramming),
            new("Advanced Databases", advancedDatabases),
            new("Networking & Security", networkingAndSecurity),
            new("Web Development", webDevelopment),
            new("Software Engineering", softwareEngineering)
        ];

        return new Student(studentId, studentName, results);
    }
}
