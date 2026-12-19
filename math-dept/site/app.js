{
  "use strict";
  const T = {
    ar: {
      brand: "قسم الرياضيات والإحصاء", brandSub: "كلية العلوم · جامعة الطائف · مساعد غير رسمي",
      title: "اسأل عن خطتك ومقرراتك ولوائح الدراسة",
      lede: "إجابات من المصادر الرسمية لجامعة الطائف، ومع كل إجابة رابط المصدر وتاريخ آخر مراجعة.",
      placeholder: "مثال: ما المتطلب السابق لنظرية الحلقات؟", send: "اسأل",
      tabAsk: "الإجابات", tabPlan: "الخطة الدراسية", tabDept: "أعضاء هيئة التدريس واللجان",
      planTitle: "خطة بكالوريوس الرياضيات",
      filter: "تصفية بالاسم أو الرمز", deptFilter: "ابحث باسم عضو أو لجنة",
      disclaimer: "مشروع مجاني غير رسمي. المعلومات منقولة من موقع جامعة الطائف مع تاريخ آخر مراجعة، فارجع دائمًا إلى المصدر الرسمي قبل أي قرار أكاديمي.",
      stats: ["ساعة في الخطة", "مقررًا", "عضو هيئة تدريس", "لجنة في القسم"],
      source: "المصدر", officialPdf: "الملف الرسمي (PDF)", officialPage: "الصفحة الرسمية", checked: "آخر مراجعة",
      draft: "يحتاج تحقق", related: "قد يفيدك أيضًا", topicsTitle: "ابدأ من هنا",
      refuseTitle: "لم أجد هذه المعلومة في المصادر الرسمية المتاحة",
      refuse: "لن أخمّن الإجابة. جرّب صياغة أخرى، أو راجع موقع القسم:", deptSite: "موقع قسم الرياضيات والإحصاء",
      types: { course: "مقرر", level: "مستوى", plan: "الخطة الدراسية", page: "معلومات القسم", committee: "لجنة", person: "عضو هيئة تدريس", faculty: "أعضاء هيئة التدريس", staff: "عضو هيئة تدريس" },
      code: "الرمز", course: "المقرر", hours: "الساعات", prereq: "المتطلب السابق", syllabus: "التوصيف", open: "عرض",
      level: n => n === 11 ? "الاختيارية والمستوى الأخير" : `المستوى ${n}`,
      levelShort: n => n === 11 ? "الاختيارية" : `م${n}`,
      levelHours: h => `${h} ساعة`,
      kinds: { math: "رياضيات", science: "علوم أساسية", university: "متطلب جامعة", english: "لغة إنجليزية" },
      planNote: p => `الطبعة ${p.edition} · ${p.total_hours} ساعة معتمدة · آخر مراجعة ${p.checked} · `,
      lastNote: "الصفحة الأخيرة في ملف الخطة لا تذكر رقم المستوى، والساعات مأخوذة من رمز المقرر.",
      deptNote: m => `من ملف اللجان الأكاديمية للقسم (${m.year}) · رئيس القسم ${m.head} · آخر مراجعة ${m.checked}. صفحة «منسوبو القسم» الرسمية فارغة، لذلك لا تتوفر الرتب والتخصصات بعد. `,
      faculty: "أعضاء هيئة التدريس", committees: "اللجان", male: "شطر الطلاب", female: "شطر الطالبات",
      chair: "الرئيس", vice: "نائبة الرئيس", coord: "المنسق", members: "الأعضاء", roles: n => n === 1 ? "مهمة واحدة في اللجان" : n === 2 ? "مهمتان في اللجان" : `${n} ${n < 11 ? "مهام" : "مهمة"} في اللجان`,
      tabPath: "مخطط المسار", tabGpa: "حاسبة المعدل", tabDeptShort: "الأعضاء واللجان",
      pathTitle: "مدقق الخطة ومخطط المسار", pathLede: "حدّد المقررات التي اجتزتها، وسيقترح المساعد ما يمكنك تسجيله الفصل القادم بحسب المتطلبات السابقة.",
      uptoLabel: "اجتزت حتى", loadLabel: "ساعات الفصل القادم", clear: "مسح التحديد", none: "—", uptoOpt: n => n === 0 ? "اختر مستوى" : `نهاية المستوى ${n}`,
      progress: "التقدم نحو التخرج", of: n => `من ${n} ساعة`, doneHrs: "ساعات مجتازة", leftHrs: "ساعات متبقية", openCount: "مقررات متاحة الآن",
      suggestTitle: "اقتراح للفصل القادم", suggestNone: "لا توجد مقررات متاحة. حدّد المقررات التي اجتزتها أولًا.",
      expected: "متبقٍ لك 24 ساعة أو أقل، فأنت طالب متوقع تخرجه ويجوز أن يصل عبؤك إلى 24 ساعة (المادة 8).",
      loadRule: "العبء الدراسي بين 12 و24 ساعة حسب المستوى (المادة 8). تأكد من الجدول المتاح مع مرشدك الأكاديمي.",
      poolNote: "من مقررات المستوى الأخير والاختيارية يكفي 16 ساعة لإكمال 138، فتأكد من الاختيار مع المرشد.",
      selectAll: "تحديد الكل", unlocks: n => !n ? "" : n === 1 ? "يفتح مقررًا واحدًا" : n === 2 ? "يفتح مقررين" : `يفتح ${n} ${n < 11 ? "مقررات" : "مقررًا"}`, needs: "يتطلب: ",
      curGpa: "المعدل التراكمي الحالي", curHrs: "الساعات المجتازة", target: "المعدل المستهدف", course: "المقرر", hours: "الساعات", grade: "التقدير المتوقع", remove: "حذف",
      addRow: "إضافة مقرر", fromPath: "استيراد مقترح مخطط المسار", coursePh: "اسم المقرر",
      gpaTitle: "حاسبة المعدل", gpaLede: "المعدل من 4 حسب المادة 28 من لائحة الدراسة والاختبارات بجامعة الطائف. أدخل معدلك الحالي ومقررات هذا الفصل وتقديراتها المتوقعة.",
      semGpa: "المعدل الفصلي", newGpa: "المعدل التراكمي الجديد", semHrs: "ساعات الفصل", totHrs: "إجمالي الساعات",
      standing: "التقدير العام", hon: ["لا تنطبق مرتبة الشرف", "ضمن نطاق مرتبة الشرف الأولى", "ضمن نطاق مرتبة الشرف الثانية"],
      honNote: "تشترط مرتبة الشرف أيضًا عدم الرسوب في أي مقرر وإنهاء المتطلبات في المدة المحددة (المادة 30).",
      need: (r, t) => `لتصل إلى ${t} تحتاج معدلًا فصليًا قدره ${r} في هذه الساعات.`,
      needImpossible: t => `لا يمكن الوصول إلى ${t} هذا الفصل حتى بتقدير أ+ في كل المقررات، فخطط له على أكثر من فصل.`,
      needDone: t => `ستصل إلى ${t} أو أكثر حتى بأدنى تقدير ناجح.`,
      warnNote: "المعدل التراكمي أقل من 1.00 يعني إنذارًا أكاديميًا، وثلاثة إنذارات متتالية قد تؤدي إلى الفصل (المادة 20).",
      emptyGpa: "أضف مقررًا واحدًا على الأقل مع ساعاته وتقديره.", scaleTitle: "سلم التقديرات (من 4)", pct: "الدرجة", weightL: "الوزن",
      repeatNote: "لا تحتسب الحاسبة حالات إعادة المقرر؛ راجع سجلك الأكاديمي للتفاصيل.",
      topics: [
        ["المتطلبات السابقة", "ما المتطلب السابق لنظرية الحلقات؟"],
        ["الحضور والحرمان", "كم نسبة الحضور المطلوبة حتى لا أحرم من الاختبار؟"],
        ["الاعتذار عن مقرر", "كم مقرر أقدر أعتذر عنه؟"],
        ["مرتبة الشرف", "مرتبة الشرف الأولى"],
        ["الاعتراض على الدرجة", "الاعتراض على درجة الاختبار النهائي"],
        ["الإرشاد الأكاديمي", "من رئيس لجنة الإرشاد الأكاديمي؟"],
        ["ساعات الخطة", "كم ساعات خطة البكالوريوس؟"],
        ["برامج الماجستير", "برامج الماجستير في القسم"],
      ],
      chips: ["مقررات المستوى السابع", "تأجيل الدراسة", "رؤية القسم", "نموذج رفع حرمان"],
    },
    en: {
      brand: "Mathematics & Statistics", brandSub: "College of Science · Taif University · unofficial helper",
      title: "Ask about your study plan, courses and regulations",
      lede: "Answers from Taif University's official sources, each with its source link and last-checked date.",
      placeholder: "e.g. What is the prerequisite of Complex Analysis?", send: "Ask",
      tabAsk: "Answers", tabPlan: "Study plan", tabDept: "Faculty & committees",
      planTitle: "B.Sc. Mathematics study plan",
      filter: "Filter by name or code", deptFilter: "Search a member or committee",
      disclaimer: "A free, unofficial project. Information is copied from Taif University's website with a last-checked date; always confirm with the official source before any academic decision.",
      stats: ["credit hours", "courses", "faculty members", "committees"],
      source: "Source", officialPdf: "Official file (PDF)", officialPage: "Official page", checked: "Last checked",
      draft: "Needs verification", related: "Also relevant", topicsTitle: "Start here",
      refuseTitle: "I could not find this in the official sources available",
      refuse: "I won't guess. Try rephrasing, or check the department site:", deptSite: "Department website",
      types: { course: "Course", level: "Level", plan: "Study plan", page: "Department", committee: "Committee", person: "Faculty member", faculty: "Faculty", staff: "Faculty member" },
      code: "Code", course: "Course", hours: "Hours", prereq: "Prerequisite", syllabus: "Syllabus", open: "View",
      level: n => n === 11 ? "Electives and final level" : `Level ${n}`,
      levelShort: n => n === 11 ? "Electives" : `L${n}`,
      levelHours: h => `${h} credit hours`,
      kinds: { math: "Mathematics", science: "Basic science", university: "University requirement", english: "English" },
      planNote: p => `Edition ${p.edition} · ${p.total_hours} credit hours · last checked ${p.checked} · `,
      lastNote: "The last page of the plan file has no level number; hours are read from the course code.",
      deptNote: m => `From the department's academic committees file (${m.year}) · head ${m.head} · last checked ${m.checked}. The official staff page is empty, so ranks and specialties are not available yet. `,
      faculty: "Faculty members", committees: "Committees", male: "Male section", female: "Female section",
      chair: "Chair", vice: "Vice chair", coord: "Coordinator", members: "Members", roles: n => `${n} committee role${n === 1 ? "" : "s"}`,
      tabPath: "Path planner", tabGpa: "GPA calculator", tabDeptShort: "Faculty & committees",
      pathTitle: "Plan checker and path planner", pathLede: "Tick the courses you have passed and the assistant suggests what you can register next semester, based on prerequisites.",
      uptoLabel: "Passed up to", loadLabel: "Next semester hours", clear: "Clear", none: "—", uptoOpt: n => n === 0 ? "Pick a level" : `End of level ${n}`,
      progress: "Progress to graduation", of: n => `of ${n} hours`, doneHrs: "Hours passed", leftHrs: "Hours left", openCount: "Courses open now",
      suggestTitle: "Suggested for next semester", suggestNone: "No courses are open. Tick the courses you have passed first.",
      expected: "You have 24 hours or fewer left, so as an expected graduate your load may reach 24 hours (Article 8).",
      loadRule: "Course load is 12 to 24 hours depending on level (Article 8). Confirm the timetable with your academic advisor.",
      poolNote: "From the final-level and elective courses, 16 hours complete the 138; confirm your choice with your advisor.",
      selectAll: "Select all", unlocks: n => n ? `unlocks ${n}` : "", needs: "Needs: ",
      curGpa: "Current cumulative GPA", curHrs: "Hours completed", target: "Target GPA", course: "Course", hours: "Hours", grade: "Expected grade", remove: "Remove",
      addRow: "Add course", fromPath: "Import planner suggestion", coursePh: "Course name",
      gpaTitle: "GPA calculator", gpaLede: "GPA out of 4 per Article 28 of Taif University's study and exam regulation. Enter your current GPA and this semester's courses with expected grades.",
      semGpa: "Semester GPA", newGpa: "New cumulative GPA", semHrs: "Semester hours", totHrs: "Total hours",
      standing: "Standing", hon: ["No honours", "Within first-class honours range", "Within second-class honours range"],
      honNote: "Honours also require no failed course and finishing on time (Article 30).",
      need: (r, t) => `To reach ${t} you need a semester GPA of ${r} on these hours.`,
      needImpossible: t => `${t} is out of reach this semester even with A+ in every course; plan it over more semesters.`,
      needDone: t => `You will reach ${t} or more even with the lowest passing grade.`,
      warnNote: "A cumulative GPA below 1.00 means an academic warning; three in a row can lead to dismissal (Article 20).",
      emptyGpa: "Add at least one course with its hours and grade.", scaleTitle: "Grade scale (out of 4)", pct: "Mark", weightL: "Weight",
      repeatNote: "The calculator does not handle repeated courses; check your academic record for those.",
      topics: [
        ["Prerequisites", "What is the prerequisite of Complex Analysis?"],
        ["Attendance", "attendance 75% barred"],
        ["Honours", "first class honours GPA"],
        ["Credit hours", "Total credit hours of the plan"],
        ["Master programs", "Applied mathematics master courses"],
        ["Vision", "Department vision"],
      ],
      chips: ["Linear Algebra credit hours", "Department vision"],
    },
  };
  /* Strings for the multi-page layout */
  Object.assign(T.ar, {
    nav: [["", "الرئيسية"], ["programs", "البرامج"], ["courses", "دليل المقررات"], ["map", "خريطة المتطلبات"], ["regulations", "اللوائح والأدلة"], ["dept", "القسم وأعضاؤه"], ["path", "مدقق الخطة"], ["gpa", "حاسبة المعدل"]],
    eyebrow: "دليل الطالب وعضو هيئة التدريس",
    home: "الرئيسية", exploreTitle: "استكشف الدليل", glanceTitle: "خطة البكالوريوس في لمحة", glanceSub: "اضغط على أي مستوى لعرض مقرراته",
    tiles: {
      programs: ["البرامج الأكاديمية", "البكالوريوس وثلاثة برامج ماجستير بخططها ومقرراتها"],
      courses: ["دليل المقررات", "وصف كل مقرر وموضوعاته ومراجعه وطريقة تقييمه"],
      regulations: ["اللوائح والأدلة", "لائحة الدراسة والاختبارات مادةً مادة، والأدلة والنماذج"],
      dept: ["القسم وأعضاؤه", "الرؤية والرسالة، وأعضاء هيئة التدريس، ولجان القسم"],
      map: ["خريطة المتطلبات", "شاهد كيف تتسلسل مقررات الخطة واضغط أي مقرر لترى ما قبله وما بعده"],
      path: ["مدقق الخطة ومخطط المسار", "حدّد ما أنهيته واعرف المتبقي للتخرج وما يمكنك تسجيله الآن"],
      gpa: ["حاسبة المعدل", "احسب معدلك الفصلي والتراكمي وما تحتاجه لهدفك"],
    },
    answersFor: q => `نتائج: «${q}»`,
    programsTitle: "البرامج الأكاديمية", programsSub: "يقدّم القسم برنامج بكالوريوس وثلاثة برامج ماجستير. لكل برنامج خطته الرسمية ومقرراته.",
    bachelor: "بكالوريوس", master: "ماجستير", creditHours: "ساعة معتمدة", levelsN: n => `${n} مستويات`, coursesN: n => `${n} مقررًا`,
    viewProgram: "عرض البرنامج", overview: "عن البرنامج", planByLevel: "الخطة حسب المستويات", files: "الملفات الرسمية",
    planFile: "الخطة الدراسية (PDF)", specFile: "توصيف البرنامج (PDF)", programPage: "صفحة البرنامج الرسمية",
    electivesT: "المقررات الاختيارية", electivesSub: "يختار الطالب منها ما تحدده الخطة.", thesis: "الرسالة",
    hoursSplit: "توزيع ساعات المستويات 1–10 حسب نوع المقرر", poolT: "المستوى الأخير والمقررات الاختيارية",
    coursesTitle: "دليل المقررات", coursesSub: n => `${n} مقررًا في خطة بكالوريوس الرياضيات، لكل مقرر رياضيات صفحة فيها وصفه وموضوعاته ومراجعه من التوصيف الرسمي.`,
    allLevels: "كل المستويات", allKinds: "كل الأنواع", results: n => n === 1 ? "مقرر واحد" : n === 2 ? "مقرران" : `${n} ${n <= 10 ? "مقررات" : "مقررًا"}`, noResults: "لا توجد مقررات تطابق البحث.",
    topicsN: n => n ? `${n} موضوعًا` : "", searchCourses: "ابحث باسم المقرر أو رمزه أو موضوع فيه",
    aboutCourse: "وصف المقرر", topicsT: "موضوعات المقرر", assessT: "توزيع الدرجات", booksT: "المراجع الأساسية",
    prereqT: "يتطلب قبله", unlocksT: "يفتح بعده", noPrereq: "لا يوجد متطلب سابق", noUnlocks: "ليس متطلبًا لمقرر آخر في الخطة",
    chainT: "موقع المقرر في سلسلة المتطلبات", syllabusBtn: "التوصيف الرسمي (PDF)", factsT: "بطاقة المقرر",
    assessNames: { quizzes: "اختبارات قصيرة", assignments: "واجبات وتقارير", midterm1: "اختبار فصلي أول", midterm2: "اختبار فصلي ثانٍ", final: "الاختبار النهائي" },
    specNote: "الوصف العربي ملخص من التوصيف الرسمي المكتوب بالإنجليزية، والموضوعات بلغة التوصيف.",
    noSpec: "لا يوجد توصيف منشور لهذا المقرر في صفحة البرنامج.", addGpa: "أضفه إلى حاسبة المعدل", inPlan: "في الخطة",
    regsTitle: "اللوائح والأدلة", regsSub: "ملخص منظّم للوائح الرسمية مع أرقام المواد ورابط كل ملف. ارجع دائمًا إلى النص الرسمي.",
    contents: "المحتويات", deptTitle: "القسم وأعضاؤه", deptSub: "نبذة عن القسم ورؤيته ورسالته، وأعضاء هيئة التدريس، ولجان القسم.",
    aboutDept: "عن القسم", pathSub: "حدّد المقررات التي اجتزتها، وسيقترح المساعد ما يمكنك تسجيله الفصل القادم بحسب المتطلبات السابقة.",
    mapTitle: "خريطة المتطلبات السابقة", mapSub: "كل مقرر في خطة البكالوريوس له متطلب أو يفتح مقررًا آخر، مرتّبًا حسب المستوى. اضغط أي مقرر لتتبّع سلسلته كاملة.",
    mapMine: "لوّن الخريطة بتقدّمي", mapHint: "اضغط مقررًا لإظهار سلسلته. اضغط مرة أخرى أو في مكان فارغ للإلغاء.",
    stDone: "أنهيته", stOpen: "متاح الآن", stLocked: "ينتظر متطلبًا", before: n => n ? `${n} قبله` : "لا متطلب قبله", after: n => n ? `${n} بعده` : "لا يفتح مقررًا", openPage: "صفحة المقرر",
    remainT: "المتبقي للتخرج", remainCore: "مقررات المستويات 1–10 المتبقية", remainPool: "من مقررات المستوى الأخير والاختيارية", openNow: "يمكنك تسجيلها الآن", waiting: "تنتظر متطلبًا", allCoreDone: "أنهيت كل مقررات المستويات 1–10.", mapLink: "عرض على خريطة المتطلبات",
    notFound: "الصفحة غير موجودة", backHome: "العودة إلى الرئيسية", footT: "روابط سريعة",
  });
  Object.assign(T.en, {
    nav: [["", "Home"], ["programs", "Programs"], ["courses", "Courses"], ["map", "Prerequisite map"], ["regulations", "Regulations"], ["dept", "Department"], ["path", "Plan checker"], ["gpa", "GPA calculator"]],
    eyebrow: "A guide for students and faculty",
    home: "Home", exploreTitle: "Explore the guide", glanceTitle: "The B.Sc. plan at a glance", glanceSub: "Pick a level to see its courses",
    tiles: {
      programs: ["Academic programs", "The B.Sc. and three M.Sc. programs with their plans"],
      courses: ["Course catalogue", "Description, topics, textbooks and assessment of each course"],
      regulations: ["Regulations & guides", "The study and exam regulation article by article, plus guides and forms"],
      dept: ["Department & people", "Vision and mission, faculty members and committees"],
      map: ["Prerequisite map", "See how the plan's courses chain together; pick one to trace it"],
      path: ["Plan checker", "Tick what you finished, see what remains and what you can register now"],
      gpa: ["GPA calculator", "Semester and cumulative GPA, and what you need for your target"],
    },
    answersFor: q => `Results: “${q}”`,
    programsTitle: "Academic programs", programsSub: "The department offers one bachelor's and three master's programs, each with an official plan.",
    bachelor: "Bachelor", master: "Master", creditHours: "credit hours", levelsN: n => `${n} levels`, coursesN: n => `${n} courses`,
    viewProgram: "View program", overview: "About the program", planByLevel: "Plan by level", files: "Official files",
    planFile: "Study plan (PDF)", specFile: "Program specification (PDF)", programPage: "Official program page",
    electivesT: "Elective courses", electivesSub: "Students choose as many as the plan requires.", thesis: "Thesis",
    hoursSplit: "Hours of levels 1–10 by course type", poolT: "Final level and electives",
    coursesTitle: "Course catalogue", coursesSub: n => `${n} courses in the B.Sc. Mathematics plan; every math course has a page with its description, topics and textbooks from the official specification.`,
    allLevels: "All levels", allKinds: "All types", results: n => `${n} course${n === 1 ? "" : "s"}`, noResults: "No courses match.",
    topicsN: n => n ? `${n} topics` : "", searchCourses: "Search by name, code or a topic",
    aboutCourse: "Course description", topicsT: "Topics", assessT: "Assessment", booksT: "Essential references",
    prereqT: "Requires", unlocksT: "Leads to", noPrereq: "No prerequisite", noUnlocks: "Not a prerequisite in the plan",
    chainT: "Prerequisite chain", syllabusBtn: "Official specification (PDF)", factsT: "Course facts",
    assessNames: { quizzes: "Quizzes", assignments: "Assignments", midterm1: "Midterm 1", midterm2: "Midterm 2", final: "Final exam" },
    specNote: "Taken from the official course specification.",
    noSpec: "No specification is published for this course on the program page.", addGpa: "Add to GPA calculator", inPlan: "In the plan",
    regsTitle: "Regulations & guides", regsSub: "An organised summary of the official regulations with article numbers and file links. Always check the official text.",
    contents: "Contents", deptTitle: "Department & people", deptSub: "About the department, its vision and mission, faculty members and committees.",
    aboutDept: "About the department", pathSub: "Tick the courses you have passed and the assistant suggests what you can register next semester.",
    mapTitle: "Prerequisite map", mapSub: "Every B.Sc. course that has or is a prerequisite, by level. Pick a course to trace its whole chain.",
    mapMine: "Colour by my progress", mapHint: "Pick a course to show its chain. Pick it again or an empty spot to clear.",
    stDone: "Done", stOpen: "Open now", stLocked: "Waiting", before: n => n ? `${n} before` : "no prerequisite", after: n => n ? `${n} after` : "leads to none", openPage: "Course page",
    remainT: "Left to graduate", remainCore: "Remaining level 1–10 courses", remainPool: "from final-level and elective courses", openNow: "You can register now", waiting: "Waiting for a prerequisite", allCoreDone: "All level 1–10 courses are done.", mapLink: "Show on the prerequisite map",
    notFound: "Page not found", backHome: "Back to home", footT: "Quick links",
  });
  const DEPT = "https://tu.edu.sa/Ar/قسم-الرياضيات-والاحصاء/247/Pages/21979/كلمة-رئيس-القسم";
  const $ = id => document.getElementById(id);
  let lang = "ar", data = null, index = null, route = [""];
  const KEY = "math-dept-tools-v1";
  let state = { done: [], load: 18, cur: "", hrs: "", target: "", rows: [] };
  try { Object.assign(state, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* ignore */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* ignore */ } };
  window.claude?.hot?.snapshot?.(() => state);
  try { lang = localStorage.getItem("lang") || "ar"; } catch (e) { /* storage unavailable */ }

  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const bidi = s => s.replace(/\b\d{6,7}-\d{1,2}\b/g, c => `<bdi class="code">${c}</bdi>`);
  const linkify = s => bidi(esc(s).replace(/https:\/\/[^\s<]+/g, u => `\u0000${u}\u0001`))
    .replace(/\u0000([^\u0001]+)\u0001/g, (_, u) => `<a href="${u}" target="_blank" rel="noopener">${u.includes("/Attachments/") ? T[lang].officialPdf + " ↗" : T[lang].officialPage + " ↗"}</a>`);
  const isEn = l => /^[\x00-\x7F]+$/.test(l.replace(/[–—’“”]/g, ""));
  const paras = (s, self) => autolink(parasRaw(s), self);
  const parasRaw = s => {
    let html = "", list = [];
    const flush = () => { if (list.length) { html += `<ul>${list.join("")}</ul>`; list = []; } };
    for (const l of s.split("\n").filter(Boolean)) {
      if (/^[-•]\s+/.test(l)) { list.push(`<li dir="auto">${linkify(l.replace(/^[-•]\s+/, ""))}</li>`); continue; }
      flush(); html += `<p class="${isEn(l) ? "en" : ""}" dir="auto">${linkify(l)}</p>`;
    }
    flush(); return html;
  };
  /* ---------- Automatic links: course codes and names, key terms, articles, people ---------- */
  let LINKS = null;
  const reEsc = x => x.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  function buildLinks() {
    const map = new Map(), add = (term, href) => { if (term && term.length >= 4 && !map.has(term)) map.set(term, href); };
    const regs = [page("regulations"), page("guides")];
    const sec = frag => { for (const [i, p] of regs.entries()) { const j = p.sections.findIndex(s => s.title.includes(frag)); if (j >= 0) return `#/regulations/r${i}-${j}`; } return "#/regulations"; };
    for (const c of data.courses) {
      add(c.code, `#/course/${c.code}`);
      if (c.kind === "math") { add(c.ar, `#/course/${c.code}`); if (c.en.includes(" ")) add(c.en, `#/course/${c.code}`); }
    }
    [["بكالوريوس الرياضيات", "#/program/bsc"], ["خطة البكالوريوس", "#/program/bsc"], ["الخطة الدراسية", "#/program/bsc"], ["B.Sc. Mathematics", "#/program/bsc"],
     ["الماجستير في الرياضيات البحتة", "#/program/msc-pure"], ["ماجستير الرياضيات البحتة", "#/program/msc-pure"], ["الرياضيات البحتة", "#/program/msc-pure"],
     ["الماجستير في الرياضيات التطبيقية", "#/program/msc-applied"], ["ماجستير الرياضيات التطبيقية", "#/program/msc-applied"], ["الرياضيات التطبيقية", "#/program/msc-applied"],
     ["الماجستير في الإحصاء", "#/program/msc-stats"], ["ماجستير الإحصاء", "#/program/msc-stats"], ["الإحصاء الرياضي", "#/program/msc-stats"],
     ["برامج الماجستير", "#/programs"], ["المتطلب السابق", "#/courses"], ["توصيف المقرر", "#/courses"], ["مخطط المسار", "#/path"], ["حاسبة المعدل", "#/gpa"],
     ["المعدل التراكمي", "#/gpa"], ["المعدل الفصلي", "#/gpa"], ["رئيس القسم", "#/dept"], ["لجان القسم", "#/dept"], ["أعضاء هيئة التدريس", "#/dept"], ["منسوبو القسم", "#/dept"],
     ["لائحة الدراسة والاختبارات", "#/regulations"]].forEach(([k, v]) => add(k, v));
    [["العبء الدراسي", "العبء"], ["الحرمان", "الحرمان"], ["نسبة الحضور", "الحرمان"], ["الاختبار البديل", "البديل"], ["الاعتذار عن", "الاعتذار"], ["تأجيل الدراسة", "تأجيل"], ["الانقطاع عن الدراسة", "تأجيل"],
     ["إعادة القيد", "إعادة القيد"], ["مرتبة الشرف", "مرتبة الشرف"], ["التقدير العام", "التقدير العام"], ["حساب المعدل", "حساب المعدل"], ["الإنذار الأكاديمي", "الإنذار"], ["الفصل من الجامعة", "الإنذار"],
     ["الاعتراض على", "الاعتراض"], ["الطالب الزائر", "الزائر"], ["الإرشاد الأكاديمي", "الإرشاد"], ["المرشد الأكاديمي", "الإرشاد"], ["السلوك والانضباط", "السلوك"], ["لائحة الدراسات العليا", "الدراسات العليا"],
     ["اختبارات التخرج", "اختبارات التخرج"], ["اللائحة التنفيذية", "اللائحة التنفيذية"]].forEach(([k, f]) => add(k, sec(f)));
    for (const c of data.dept.committees) add(c.name, `#/dept/q/${encodeURIComponent(c.name)}`);
    for (const p of data.dept.people) add(p.name, `#/dept/q/${encodeURIComponent(p.name)}`);
    const arts = {};
    regs[0].sections.forEach((s, j) => { for (const m of s.text.matchAll(/الماد(?:ة|تان)\s+(\d+)(?:\s+و\s?(\d+))?/g)) { arts[m[1]] ??= `#/regulations/r0-${j}`; if (m[2]) arts[m[2]] ??= `#/regulations/r0-${j}`; } });
    const terms = [...map.keys()].sort((a, b) => b.length - a.length).map(reEsc);
    LINKS = { map, arts, re: new RegExp(`(?<=^|[^\\p{L}\\p{N}]|(?:^|[^\\p{L}])[وفبل])(${terms.join("|")}|الماد(?:ة|تين|تان)\\s+\\d+)(?![\\p{L}\\p{N}])`, "gu") };
  }
  // Links key phrases inside already-escaped HTML; skips text inside <a> and links each target once per block.
  function autolink(html, self) {
    if (!data) return html;
    if (!LINKS) buildLinks();
    const used = new Set(self ? [self] : []);
    let inA = 0;
    return html.split(/(<[^>]+>)/).map(part => {
      if (part.startsWith("<")) { if (/^<a\b/i.test(part)) inA++; else if (/^<\/a>/i.test(part)) inA--; return part; }
      if (inA) return part;
      return part.replace(LINKS.re, m => {
        const art = m.match(/\d+$/), href = art && m.startsWith("الماد") ? LINKS.arts[art[0]] : LINKS.map.get(m);
        if (!href || used.has(href)) return m;
        used.add(href);
        return `<a class="xref" href="${href}">${m}</a>`;
      });
    }).join("");
  }
  const initials = n => n.replace(/^(أ\.د\.|د\.|أ\.)\s*/, "").trim().charAt(0);
  const cname = c => lang === "ar" ? c.ar : c.en;
  const byCode = () => Object.fromEntries(data.courses.map(c => [c.code, c]));
  const page = slug => data.pages.find(p => p.slug === slug);
  const ext = (href, label, cls = "btn-line") => `<a class="${cls}" href="${esc(href)}" target="_blank" rel="noopener">${esc(label)} ↗</a>`;
  const ICON = {
    programs: '<path d="M4 9l8-4 8 4-8 4-8-4z"/><path d="M8 11v4c0 1.5 2 3 4 3s4-1.5 4-3v-4"/>',
    courses: '<path d="M5 4h10a3 3 0 013 3v13H8a3 3 0 01-3-3V4z"/><path d="M5 17a3 3 0 013-3h10"/>',
    regulations: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    dept: '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6M15 20c0-2.5 1-4.5 4-4.5"/>',
    path: '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h5a3 3 0 000-6h-2a3 3 0 010-6h5"/>',
    gpa: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M8 15h2M12 15h2M16 11v6"/>',
  };
  const icon = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICON[k]}</svg>`;

  function source(d) {
    const t = T[lang], pdf = d.source.includes("/Attachments/");
    return `<div class="src"><span>${t.source}: <a href="${esc(d.source)}" target="_blank" rel="noopener">${pdf ? t.officialPdf : t.officialPage} ↗</a></span><span>${t.checked}: <bdi>${esc(d.checked)}</bdi></span></div>`;
  }
  function card(hit, full) {
    const t = T[lang], d = hit.doc, code = d.id.startsWith("course:") ? d.id.slice(7) : null;
    const more = code && byCode()[code]?.desc_ar ? `<a class="more" href="#/course/${code}">${lang === "ar" ? "صفحة المقرر الكاملة" : "Full course page"} ←</a>` : "";
    return `<article class="answer"><div class="kicker"><span class="tag">${t.types[d.type] || t.types.page}</span>${d.status === "draft" ? `<span class="tag warn">${t.draft}</span>` : ""}</div>
      <h3 dir="auto">${code && byCode()[code] ? `<a href="#/course/${code}">${bidi(esc(d.title))}</a>` : bidi(esc(d.title))}</h3>${full ? `<div class="body">${paras(d.text, code ? `#/course/${code}` : null)}</div>` : ""}${more}${source(d)}</article>`;
  }

  /* ---------- Page chrome ---------- */
  function head(title, sub, crumbs = [], facts = []) {
    const t = T[lang];
    $("hero").hidden = true; $("pagehead").hidden = false;
    $("crumbs").innerHTML = [[`#/`, t.home], ...crumbs].map(([h, l], i, a) => i === a.length - 1 && !h ? `<span>${esc(l)}</span>` : `<a href="${h}">${esc(l)}</a>`).join('<i aria-hidden="true">/</i>');
    $("ptitle").innerHTML = title; $("psub").innerHTML = sub || ""; $("psub").hidden = !sub;
    $("pfacts").innerHTML = facts.map(([v, l]) => `<div><b>${v}</b><span>${esc(l)}</span></div>`).join(""); $("pfacts").hidden = !facts.length;
  }
  function renderNav() {
    const cur = route[0] === "program" ? "programs" : route[0] === "course" ? "courses" : route[0] === "ask" ? "" : route[0];
    $("nav").innerHTML = T[lang].nav.map(([k, l]) => `<a href="#/${k}" ${k === cur ? 'aria-current="page"' : ""}>${esc(l)}</a>`).join("");
    $("footNav").innerHTML = `<b>${T[lang].footT}</b>` + T[lang].nav.slice(1).map(([k, l]) => `<a href="#/${k}">${esc(l)}</a>`).join("") +
      (data?.sources?.updated ? `<span class="fresh"><i aria-hidden="true"></i>${lang === "ar" ? `آخر تحقق آلي من ${data.sources.count} مصدرًا رسميًا: ` : `Last automatic check of ${data.sources.count} official sources: `}<bdi>${esc(data.sources.updated)}</bdi></span>` : "");
  }
  function renderStats() {
    const t = T[lang], n = [data.plan.total_hours, data.courses.length, data.dept.people.length, data.dept.committees.length];
    $("stats").innerHTML = n.map((v, i) => `<div><dd>${esc(v)}</dd><dt>${t.stats[i]}</dt></div>`).join("");
  }

  /* ---------- Home and answers ---------- */
  function viewHome(q) {
    const t = T[lang];
    $("hero").hidden = false; $("pagehead").hidden = true;
    let html = "";
    if (q) {
      $("q").value = q;
      const a = MathSearch.answer(index, q);
      html += `<section class="results"><h2 class="sec">${esc(t.answersFor(q))}</h2>` + (a.ok ? card(a.top, true) +
        (a.related.length ? `<div class="related"><h4>${t.related}</h4>${a.related.map(h => card(h, true)).join("")}</div>` : "")
        : `<article class="answer refuse"><h3>${t.refuseTitle}</h3><div class="body"><p>${t.refuse} <a href="${DEPT}" target="_blank" rel="noopener">${t.deptSite} ↗</a></p></div></article>`) + `</section>`;
    }
    html += `<section><h2 class="sec">${t.exploreTitle}</h2><div class="tiles">` +
      Object.entries(t.tiles).map(([k, [h, p]]) => `<a class="tile" href="#/${k}">${icon(k)}<b>${esc(h)}</b><span>${esc(p)}</span></a>`).join("") + `</div></section>`;
    const lv = [...new Set(data.courses.map(c => c.level))].sort((a, b) => a - b);
    const max = Math.max(...lv.filter(l => l < 11).map(l => data.courses.filter(c => c.level === l).reduce((s, c) => s + c.hours, 0)));
    html += `<section><div class="sec-head"><h2 class="sec">${t.glanceTitle}</h2><span class="note">${t.glanceSub}</span></div><div class="glance">` +
      lv.map(l => {
        const cs = data.courses.filter(c => c.level === l), h = cs.reduce((s, c) => s + c.hours, 0);
        const math = cs.filter(c => c.kind === "math").reduce((s, c) => s + c.hours, 0);
        return `<a href="#/program/bsc/${l}" class="lv${l === 11 ? " pool" : ""}"><span class="lv-n">${esc(t.levelShort(l))}</span>
          <span class="lv-bar"><i style="height:${l === 11 ? 100 : Math.round(h / max * 100)}%"><em style="height:${h ? Math.round(math / h * 100) : 0}%"></em></i></span>
          <span class="lv-h">${l === 11 ? "16+" : h}</span><span class="lv-c">${esc(t.coursesN(cs.length))}</span></a>`;
      }).join("") + `</div><div class="legend"><span><i class="kind k-math"></i>${t.kinds.math}</span><span><i class="kind k-other"></i>${lang === "ar" ? "مقررات أخرى" : "Other courses"}</span></div></section>`;
    html += `<section><h2 class="sec">${t.topicsTitle}</h2><div class="topics">` +
      t.topics.map(([title, qq]) => `<button type="button" class="topic" data-q="${esc(qq)}"><b>${esc(title)}</b><span>${esc(qq)}</span></button>`).join("") + `</div></section>`;
    $("view").innerHTML = html;
  }

  /* ---------- Programs ---------- */
  function mscHours(p) {
    return Object.values(p.levels).flat().reduce((s, c) => s + (c[0].startsWith("E") ? 3 : Number(c[0].split("-")[1])), 0);
  }
  function viewPrograms() {
    const t = T[lang], M = data.msc.programs;
    head(esc(t.programsTitle), esc(t.programsSub), [["", t.programsTitle]]);
    const intro = slug => { const s = page("programs/" + slug)?.sections[0]?.text.split("\n")[0] || ""; return s.length > 230 ? s.slice(0, 230).replace(/\s\S*$/, "") + "…" : s; };
    const bsc = { key: "bsc", slug: "bsc-math", deg: t.bachelor, name: lang === "ar" ? "بكالوريوس الرياضيات" : "B.Sc. in Mathematics", h: data.plan.total_hours, lv: 10, n: data.courses.length };
    const ms = Object.entries(M).map(([k, p]) => ({ key: k, slug: k, deg: t.master, name: lang === "ar" ? p.ar : p.en, h: mscHours(p), lv: 4, n: Object.values(p.levels).flat().length + p.electives.length }));
    $("view").innerHTML = `<div class="progs">` + [bsc, ...ms].map((p, i) => `<a class="prog${i ? "" : " feature"}" href="#/program/${p.key}">
      <span class="deg">${esc(p.deg)}</span><h3>${esc(p.name)}</h3><p class="pdesc">${esc(intro(p.slug))}</p>
      <dl><div><dt>${t.creditHours}</dt><dd>${p.h}</dd></div><div><dt>${lang === "ar" ? "المستويات" : "Levels"}</dt><dd>${p.lv}</dd></div><div><dt>${lang === "ar" ? "المقررات" : "Courses"}</dt><dd>${p.n}</dd></div></dl>
      <span class="go">${t.viewProgram} ←</span></a>`).join("") + `</div>`;
  }

  function courseRow(c, t) {
    const B = byCode(), pre = c.prereq.map(p => B[p] ? `<a href="#/course/${p}">${esc(cname(B[p]))}</a>` : esc(p)).join("، ");
    const name = c.desc_ar ? `<a href="#/course/${c.code}">${esc(cname(c))}</a>` : esc(cname(c));
    return `<tr><td data-l="${t.course}"><i class="kind k-${c.kind}" title="${esc(t.kinds[c.kind])}"></i>${name}</td><td data-l="${t.code}"><bdi class="code">${esc(c.code)}</bdi></td>
      <td data-l="${t.hours}" class="num">${c.hours}</td><td data-l="${t.prereq}">${pre || '<span class="muted">—</span>'}</td></tr>`;
  }
  function viewBsc(focus) {
    const t = T[lang], P = page("programs/bsc-math"), C = data.courses;
    const levels = [...new Set(C.map(c => c.level))].sort((a, b) => a - b);
    head(lang === "ar" ? "بكالوريوس الرياضيات" : "B.Sc. in Mathematics", esc(t.planNote(data.plan)).replace(/ · $/, ""),
      [["#/programs", t.programsTitle], ["", lang === "ar" ? "بكالوريوس الرياضيات" : "B.Sc. Mathematics"]],
      [[data.plan.total_hours, t.creditHours], [10, lang === "ar" ? "مستويات" : "levels"], [C.length, lang === "ar" ? "مقررًا في الخطة" : "courses"], [C.filter(c => c.kind === "math").length, lang === "ar" ? "مقرر رياضيات" : "math courses"]]);
    const kinds = Object.keys(t.kinds), lead = C.filter(c => c.level <= 10), tot = lead.reduce((s, c) => s + c.hours, 0);
    const split = kinds.map(k => [k, lead.filter(c => c.kind === k).reduce((s, c) => s + c.hours, 0)]);
    const sec = P.sections.filter(s => !/ملفات/.test(s.title));
    $("view").innerHTML = `<div class="split">
      <div class="prose">${sec.map(s => `<section class="block"><h2>${esc(s.title)}</h2>${paras(s.text, "#/program/bsc")}</section>`).join("")}</div>
      <aside class="side"><div class="box"><h3>${t.hoursSplit}</h3><div class="hbar">${split.map(([k, h]) => `<i class="k-${k}" style="flex:${h}" title="${esc(t.kinds[k])}: ${h}"></i>`).join("")}</div>
        <dl class="kv">${split.map(([k, h]) => `<dt><i class="kind k-${k}"></i>${t.kinds[k]}</dt><dd>${h}</dd>`).join("")}<dt>${t.poolT}</dt><dd>${data.plan.total_hours - tot}</dd></dl></div>
        <div class="box"><h3>${t.files}</h3><div class="stackbtn">${ext(data.plan.source, t.planFile)}${ext(data.plan.source_page, t.programPage)}</div></div></aside></div>
      <h2 class="sec" id="plan-top">${t.planByLevel}</h2>
      <div class="levels scroll">${levels.map(l => `<a href="#/program/bsc/${l}">${esc(t.levelShort(l))}</a>`).join("")}</div>
      <div class="legend">${Object.entries(t.kinds).map(([k, v]) => `<span><i class="kind k-${k}"></i>${v}</span>`).join("")}</div>` +
      levels.map(l => {
        const cs = C.filter(c => c.level === l), hrs = cs.reduce((s, c) => s + c.hours, 0);
        return `<section class="level" id="lv-${l}"><header><h3>${esc(t.level(l))}</h3><span>${l === 11 ? esc(t.lastNote) : esc(t.levelHours(hrs))}</span></header>
          <div class="scroll"><table class="stack"><thead><tr><th>${t.course}</th><th>${t.code}</th><th>${t.hours}</th><th>${t.prereq}</th></tr></thead><tbody>${cs.map(c => courseRow(c, t)).join("")}</tbody></table></div></section>`;
      }).join("");
    if (focus) document.getElementById("lv-" + focus)?.scrollIntoView({ block: "start" });
  }
  function viewMsc(key) {
    const t = T[lang], p = data.msc.programs[key], P = page("programs/" + key);
    if (!p) return viewMissing();
    const name = lang === "ar" ? p.ar : p.en, all = Object.values(p.levels).flat();
    head(esc(name), esc(lang === "ar" ? data.msc.meta.note_ar : data.msc.meta.note_en), [["#/programs", t.programsTitle], ["", name]],
      [[mscHours(p), t.creditHours], [4, lang === "ar" ? "مستويات" : "levels"], [all.filter(c => !c[0].startsWith("E") && !c[0].startsWith("202699")).length, lang === "ar" ? "مقررات إجبارية" : "required courses"], [p.electives.length, lang === "ar" ? "مقررًا اختياريًا متاحًا" : "electives offered"]]);
    const row = c => `<tr><td data-l="${t.course}">${esc(lang === "ar" ? c[1] : c[2])}${lang === "ar" ? `<small class="en-sub">${esc(c[2])}</small>` : ""}</td><td data-l="${t.code}">${c[0].startsWith("E") ? '<span class="muted">—</span>' : `<bdi class="code">${esc(c[0])}</bdi>`}</td><td data-l="${t.hours}" class="num">${c[0].startsWith("E") ? 3 : c[0].split("-")[1]}</td></tr>`;
    const sec = (P?.sections || []).filter(s => !/ملفات|مقررات/.test(s.title));
    $("view").innerHTML = `<div class="split"><div class="prose">${sec.map(s => `<section class="block"><h2>${esc(s.title)}</h2>${paras(s.text, "#/program/" + key)}</section>`).join("")}
        <h2 class="sec">${t.planByLevel}</h2><div class="lvgrid">` +
      Object.entries(p.levels).map(([l, cs]) => `<section class="level"><header><h3>${esc(t.level(Number(l)))}</h3><span>${esc(t.levelHours(cs.reduce((s, c) => s + (c[0].startsWith("E") ? 3 : Number(c[0].split("-")[1])), 0)))}</span></header>
        <table class="stack"><thead><tr><th>${t.course}</th><th>${t.code}</th><th>${t.hours}</th></tr></thead><tbody>${cs.map(row).join("")}</tbody></table></section>`).join("") +
      `</div><h2 class="sec">${t.electivesT}</h2><p class="note">${t.electivesSub}</p><table class="stack"><thead><tr><th>${t.course}</th><th>${t.code}</th><th>${t.hours}</th></tr></thead><tbody>${p.electives.map(row).join("")}</tbody></table></div>
      <aside class="side"><div class="box"><h3>${t.files}</h3><div class="stackbtn">${ext(p.plan, t.planFile)}${p.spec ? ext(p.spec, t.specFile) : ""}${ext(p.page, t.programPage)}</div></div>
      <div class="box"><h3>${lang === "ar" ? "برامج أخرى" : "Other programs"}</h3><div class="stackbtn">${["bsc", ...Object.keys(data.msc.programs)].filter(k => k !== key).map(k => `<a class="btn-line" href="#/program/${k}">${esc(k === "bsc" ? (lang === "ar" ? "بكالوريوس الرياضيات" : "B.Sc. Mathematics") : (lang === "ar" ? data.msc.programs[k].ar : data.msc.programs[k].en))}</a>`).join("")}</div></div></aside></div>`;
  }

  /* ---------- Course catalogue and course pages ---------- */
  const cat = { q: "", level: "", kind: "math" };
  function viewCourses() {
    const t = T[lang], C = data.courses;
    head(esc(t.coursesTitle), esc(t.coursesSub(C.length)), [["", t.coursesTitle]]);
    const levels = [...new Set(C.map(c => c.level))].sort((a, b) => a - b);
    $("view").innerHTML = `<div class="toolbar">
      <input id="cq" class="filter wide" type="search" placeholder="${esc(t.searchCourses)}" value="${esc(cat.q)}" aria-label="${esc(t.searchCourses)}">
      <select id="cl" class="filter" aria-label="${esc(t.allLevels)}"><option value="">${t.allLevels}</option>${levels.map(l => `<option value="${l}" ${String(l) === cat.level ? "selected" : ""}>${esc(t.level(l))}</option>`).join("")}</select>
      <div class="seg" role="group">${[["", t.allKinds], ...Object.entries(t.kinds)].map(([k, v]) => `<button type="button" data-kind="${k}" aria-pressed="${k === cat.kind}">${esc(v)}</button>`).join("")}</div>
      </div><p class="note" id="ccount"></p><div id="cgrid" class="cgrid"></div>`;
    const draw = () => {
      const f = MathSearch.normalize(cat.q.trim());
      const rows = C.filter(c => (!cat.level || String(c.level) === cat.level) && (!cat.kind || c.kind === cat.kind) &&
        (!f || MathSearch.normalize([c.ar, c.en, c.code, c.desc_ar, ...(c.topics || [])].join(" ")).includes(f)));
      $("ccount").textContent = t.results(rows.length);
      $("cgrid").innerHTML = rows.length ? rows.map(c => `<a class="ccard k-b-${c.kind}" href="#/course/${c.code}">
        <div class="ctop"><bdi class="code">${esc(c.code)}</bdi><span class="pill">${esc(t.levelShort(c.level))}</span></div>
        <h3>${esc(cname(c))}</h3><p class="en-sub">${esc(lang === "ar" ? c.en : c.ar)}</p>
        ${c.desc_ar ? `<p class="cdesc">${esc(lang === "ar" ? c.desc_ar : c.desc_en)}</p>` : ""}
        <div class="cmeta"><span><i class="kind k-${c.kind}"></i>${esc(t.kinds[c.kind])}</span><span>${lang === "ar" ? `${c.hours} ساعات` : `${c.hours} h`}</span>${c.topics?.length ? `<span>${esc(t.topicsN(c.topics.length))}</span>` : ""}</div></a>`).join("") : `<p class="empty">${t.noResults}</p>`;
    };
    $("cq").addEventListener("input", e => { cat.q = e.target.value; draw(); });
    $("cl").addEventListener("change", e => { cat.level = e.target.value; draw(); });
    $("view").querySelector(".seg").addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return;
      cat.kind = b.dataset.kind; $("view").querySelectorAll(".seg button").forEach(x => x.setAttribute("aria-pressed", x === b)); draw();
    });
    draw();
  }

  const PALETTE = ["#7aa6a9", "#4f8f94", "#c98b5b", "#b5652f", "#0b5d63"];
  function viewCourse(code) {
    const t = T[lang], B = byCode(), c = B[code];
    if (!c) return viewMissing();
    head(esc(cname(c)), `<span dir="auto">${esc(lang === "ar" ? c.en : c.ar)}</span>`, [["#/courses", t.coursesTitle], ["", cname(c)]],
      [[`<bdi>${esc(c.code)}</bdi>`, t.code], [c.hours, t.creditHours], [esc(t.levelShort(c.level)), lang === "ar" ? "المستوى" : "level"], [esc(t.kinds[c.kind]), lang === "ar" ? "النوع" : "type"]]);
    const mini = x => `<a class="mini" href="#/course/${x.code}"><bdi class="code">${esc(x.code)}</bdi><b>${esc(cname(x))}</b><small>${esc(t.levelShort(x.level))}</small></a>`;
    const pre = c.prereq.map(p => B[p]).filter(Boolean), nxt = (c.unlocks || []).map(p => B[p]).filter(Boolean);
    const A = c.assessment || [];
    const assess = A.length ? `<section class="block"><h2>${t.assessT}</h2><div class="abar">${A.map(([k, v], i) => `<i style="flex:${v};background:${PALETTE[i % 5]}"><span>${v}%</span></i>`).join("")}</div>
      <ul class="alegend">${A.map(([k, v], i) => `<li><i style="background:${PALETTE[i % 5]}"></i>${esc(t.assessNames[k] || k)}<b>${v}%</b></li>`).join("")}</ul></section>` : "";
    const sameLevel = data.courses.filter(x => x.level === c.level && x.code !== c.code && x.kind === "math");
    $("view").innerHTML = `<div class="split">
      <div class="prose">
        ${c.desc_ar ? `<section class="block"><h2>${t.aboutCourse}</h2><p class="lead" dir="auto">${autolink(esc(lang === "ar" ? c.desc_ar : c.desc_en), `#/course/${c.code}`)}</p>${lang === "ar" && c.desc_en ? `<p class="en keep" dir="ltr">${esc(c.desc_en)}</p>` : ""}</section>` : `<section class="block"><p class="callout">${t.noSpec}</p></section>`}
        ${c.topics?.length ? `<section class="block"><h2>${t.topicsT} <span class="count">${c.topics.length}</span></h2><ol class="topiclist" dir="ltr">${c.topics.map(x => `<li>${esc(x)}</li>`).join("")}</ol></section>` : ""}
        ${assess}
        ${c.books?.length ? `<section class="block"><h2>${t.booksT}</h2><ul class="books" dir="ltr">${c.books.map(b => `<li>${esc(b)}</li>`).join("")}</ul></section>` : ""}
        <section class="block"><h2>${t.chainT}</h2><div class="chain">
          <div><h4>${t.prereqT}</h4>${pre.length ? pre.map(mini).join("") : `<p class="muted">${t.noPrereq}</p>`}</div>
          <div class="here"><h4>${lang === "ar" ? "هذا المقرر" : "This course"}</h4><div class="mini cur"><bdi class="code">${esc(c.code)}</bdi><b>${esc(cname(c))}</b><small>${esc(t.levelShort(c.level))}</small></div></div>
          <div><h4>${t.unlocksT}</h4>${nxt.length ? nxt.map(mini).join("") : `<p class="muted">${t.noUnlocks}</p>`}</div></div></section>
        ${c.desc_ar ? `<p class="callout">${t.specNote}</p>` : ""}
      </div>
      <aside class="side">
        <div class="box"><h3>${t.factsT}</h3><dl class="kv"><dt>${t.code}</dt><dd><bdi class="code">${esc(c.code)}</bdi></dd><dt>${t.hours}</dt><dd>${c.hours}</dd><dt>${lang === "ar" ? "المستوى" : "Level"}</dt><dd>${esc(t.level(c.level))}</dd><dt>${lang === "ar" ? "النوع" : "Type"}</dt><dd>${esc(t.kinds[c.kind])}</dd></dl>
          <div class="stackbtn">${c.syllabus ? ext(c.syllabus, t.syllabusBtn, "btn-solid") : ""}<button type="button" class="btn-line" id="toGpa">${t.addGpa}</button><a class="btn-line" href="#/program/bsc/${c.level}">${t.inPlan}: ${esc(t.levelShort(c.level))}</a><a class="btn-line" href="#/map/${c.code}">${t.mapLink}</a></div></div>
        ${sameLevel.length ? `<div class="box"><h3>${lang === "ar" ? "مقررات أخرى في المستوى نفسه" : "Same level"}</h3><div class="minis">${sameLevel.map(mini).join("")}</div></div>` : ""}
      </aside></div>`;
    $("toGpa").addEventListener("click", () => {
      if (!state.rows.some(r => r.name === c.ar || r.name === c.en)) state.rows = [...state.rows.filter(r => r.name), { name: cname(c), hours: c.hours, grade: "A" }];
      save(); location.hash = "#/gpa";
    });
  }


  /* ---------- Prerequisite map ---------- */
  const mapState = { focus: null, mine: true };
  function viewMap() {
    const t = T[lang], C = data.courses, B = byCode();
    head(esc(t.mapTitle), esc(t.mapSub), [["", t.mapTitle]]);
    const linked = new Set(); C.forEach(c => c.prereq.forEach(p => { linked.add(p); linked.add(c.code); }));
    const nodes = C.filter(c => linked.has(c.code) || c.kind === "math");
    const levels = [...new Set(nodes.map(c => c.level))].sort((a, b) => a - b);
    const W = 1120, NW = 150, NH = 50, GX = 12, PADX = 110, per = Math.floor((W - PADX + GX) / (NW + GX)), BAND = 36;
    const pos = {}; let y = 16; const bands = [];
    // order each level by the mean position of its prerequisites to keep edges short
    for (const l of levels) {
      let cs = nodes.filter(c => c.level === l);
      const key = c => { const xs = c.prereq.map(p => pos[p]?.x).filter(v => v != null); return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : (c.kind === "math" ? 0 : 1e4); };
      cs = cs.map(c => [key(c), c]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
      const rows = Math.ceil(cs.length / per), top = y;
      cs.forEach((c, i) => {
        const r = Math.floor(i / per), inRow = Math.min(per, cs.length - r * per), k = i % per;
        const x0 = PADX + ((W - PADX) - (inRow * NW + (inRow - 1) * GX)) / 2 + k * (NW + GX);
        pos[c.code] = { x: x0, y: top + r * (NH + 22) };
      });
      y = top + rows * (NH + 22) - 22 + BAND;
      bands.push([l, top - 10, y - BAND + 10]);
    }
    const H = y;
    const X = x => lang === "ar" ? W - x - NW : x, LX = lang === "ar" ? W - 10 : 10;
    const done = new Set(state.done), open = new Set(MathTools.available(C, state.done).map(c => c.code));
    const st = c => done.has(c) ? "done" : open.has(c) ? "open" : "locked";
    const edges = nodes.flatMap(c => c.prereq.filter(p => pos[p]).map(p => [p, c.code]));
    const short = s => s.length > 24 ? s.slice(0, 23) + "…" : s;
    const svg = `<svg class="pmap${mapState.mine ? " mine" : ""}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.mapTitle)}">
      ${bands.map(([l, a, b], i) => `<rect class="band${i % 2 ? " alt" : ""}" x="0" y="${a}" width="${W}" height="${b - a}" rx="10"/><text class="bandl" x="${LX}" y="${a + 24}" text-anchor="start">${esc(t.level(l))}</text>`).join("")}
      <g class="edges">${edges.map(([a, b]) => { const p = pos[a], q = pos[b], x1 = X(p.x) + NW / 2, y1 = p.y + NH, x2 = X(q.x) + NW / 2, y2 = q.y, m = (y2 - y1) / 2;
        return `<path data-e="${a}>${b}" d="M${x1} ${y1} C${x1} ${y1 + m} ${x2} ${y2 - m} ${x2} ${y2 - 4}"/>`; }).join("")}</g>
      <g class="nodes">${nodes.map(c => { const p = pos[c.code];
        return `<g class="node k-n-${c.kind} s-${st(c.code)}" data-code="${c.code}" tabindex="0" role="button" aria-label="${esc(cname(c))}" transform="translate(${X(p.x)} ${p.y})">
          <title>${esc(cname(c))} · ${esc(c.code)}</title><rect width="${NW}" height="${NH}" rx="10"/><rect class="stripe" width="5" height="${NH - 16}" y="8" x="${lang === "ar" ? NW - 9 : 4}" rx="2.5"/>
          <text x="${NW / 2}" y="21" text-anchor="middle" class="nm">${esc(short(cname(c)))}</text><text x="${NW / 2}" y="38" text-anchor="middle" class="cd">${esc(c.code)}</text></g>`; }).join("")}</g></svg>`;
    $("view").innerHTML = `<div class="maptools"><label class="switch"><input type="checkbox" id="mine" ${mapState.mine ? "checked" : ""}><span>${t.mapMine}</span></label>
      <div class="legend inline"><span><i class="sw s-done"></i>${t.stDone}</span><span><i class="sw s-open"></i>${t.stOpen}</span><span><i class="sw s-locked"></i>${t.stLocked}</span></div>
      <a class="btn-line" href="#/path">${esc(t.tiles.path[0])}</a></div>
      <p class="note">${t.mapHint}</p><div class="mapwrap"><div class="scroll mapscroll">${svg}</div><aside id="mapInfo" class="box mapinfo" hidden></aside></div>`;
    const svgEl = $("view").querySelector("svg");
    const up = code => { const out = new Set(), go = c => (B[c]?.prereq || []).forEach(p => { if (!out.has(p)) { out.add(p); go(p); } }); go(code); return out; };
    const down = code => { const out = new Set(), go = c => (B[c]?.unlocks || []).forEach(p => { if (!out.has(p)) { out.add(p); go(p); } }); go(code); return out; };
    const focus = code => {
      mapState.focus = code;
      svgEl.classList.toggle("focus", !!code);
      const info = $("mapInfo");
      if (!code) { svgEl.querySelectorAll(".on").forEach(n => n.classList.remove("on", "cur", "anc", "desc")); info.hidden = true; return; }
      const a = up(code), d = down(code), keep = new Set([code, ...a, ...d]);
      svgEl.querySelectorAll(".node").forEach(n => { const k = n.dataset.code; n.classList.toggle("on", keep.has(k)); n.classList.toggle("cur", k === code); n.classList.toggle("anc", a.has(k)); n.classList.toggle("desc", d.has(k)); });
      svgEl.querySelectorAll("[data-e]").forEach(e => { const [x, z] = e.dataset.e.split(">"); e.classList.toggle("on", keep.has(x) && keep.has(z) && (a.has(x) || x === code) === (a.has(z) || z === code) || (x === code && d.has(z)) || (z === code && a.has(x))); });
      const c = B[code], list = s => [...s].map(k => B[k]).sort((p, q) => p.level - q.level).map(x => `<a class="mini" href="#/course/${x.code}"><b>${esc(cname(x))}</b><small>${esc(t.levelShort(x.level))} · ${esc(x.code)}</small></a>`).join("");
      info.hidden = false;
      info.innerHTML = `<button type="button" class="btn-x x" id="mapClose" aria-label="${lang === "ar" ? "إغلاق" : "Close"}">×</button><span class="tag">${esc(t.levelShort(c.level))} · ${c.hours} ${lang === "ar" ? "ساعات" : "h"}</span><h3>${esc(cname(c))}</h3>
        <p class="note">${esc({ done: t.stDone, open: t.stOpen, locked: t.stLocked }[st(code)])} · ${esc(t.before(a.size))} · ${esc(t.after(d.size))}</p>
        ${a.size ? `<h4>${t.prereqT}</h4><div class="minis">${list(a)}</div>` : ""}${d.size ? `<h4>${t.unlocksT}</h4><div class="minis">${list(d)}</div>` : ""}
        <a class="btn-solid" href="#/course/${code}">${t.openPage}</a>`;
      $("mapClose").addEventListener("click", () => focus(null));
    };
    svgEl.addEventListener("click", e => { const n = e.target.closest(".node"); focus(n && n.dataset.code !== mapState.focus ? n.dataset.code : null); });
    svgEl.addEventListener("keydown", e => { const n = e.target.closest(".node"); if (n && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); focus(n.dataset.code === mapState.focus ? null : n.dataset.code); } });
    $("mine").addEventListener("change", e => { mapState.mine = e.target.checked; svgEl.classList.toggle("mine", mapState.mine); });
    mapState.focus = route[1] && B[route[1]] ? route[1] : null;
    if (mapState.focus) { focus(mapState.focus); svgEl.querySelector(`[data-code="${mapState.focus}"]`)?.scrollIntoView({ block: "center", inline: "nearest" }); }
  }

  /* ---------- Regulations, department ---------- */
  function viewRegs() {
    const t = T[lang], P = [page("regulations"), page("guides")];
    head(esc(t.regsTitle), esc(t.regsSub), [["", t.regsTitle]]);
    $("view").innerHTML = `<div class="reader"><nav class="toc"><h3>${t.contents}</h3>${P.map((p, i) => `<b>${esc(lang === "ar" ? p.title_ar : p.title_en)}</b><ol>${p.sections.map((s, j) => `<li><a href="#/regulations/r${i}-${j}" data-to="r${i}-${j}">${esc(s.title)}</a></li>`).join("")}</ol>`).join("")}</nav>
      <div class="prose">${P.map((p, i) => `<header class="doc-head"><h2>${esc(lang === "ar" ? p.title_ar : p.title_en)}</h2><div class="stackbtn row">${ext(p.source, p.source.includes("/Attachments/") ? t.officialPdf : t.officialPage)}<span class="muted">${t.checked}: <bdi>${esc(p.checked)}</bdi></span></div></header>` +
        p.sections.map((s, j) => `<section class="block art" id="r${i}-${j}"><h3>${esc(s.title)}</h3>${paras(s.text, `#/regulations/r${i}-${j}`)}${s.source !== p.source ? `<p class="src-inline">${ext(s.source, s.source.includes("/Attachments/") ? t.officialPdf : t.officialPage, "lnk")}</p>` : ""}</section>`).join("")).join("")}</div></div>`;
    $("view").querySelector(".toc").addEventListener("click", e => { const a = e.target.closest("[data-to]"); if (!a) return; e.preventDefault(); document.getElementById(a.dataset.to)?.scrollIntoView({ block: "start", behavior: "smooth" }); });
  }

  const deptF = { q: "" };
  function viewDept() {
    const t = T[lang], P = page("department"), d = data.dept;
    head(esc(t.deptTitle), esc(t.deptSub), [["", t.deptTitle]], [[d.people.length, t.stats[2]], [d.committees.length, t.stats[3]], [d.people.filter(p => p.section === "male").length, t.male], [d.people.filter(p => p.section === "female").length, t.female]]);
    const about = P.sections.filter(s => !/لجان/.test(s.title));
    $("view").innerHTML = `<div class="about">${about.map((s, i) => `<section class="block${i < 2 ? " wide" : ""}"><h2>${esc(s.title)}</h2>${paras(s.text, "#/dept")}</section>`).join("")}</div>
      <div class="head"><div><h2 class="sec">${t.tabDept}</h2><p class="note" id="deptNote"></p></div>
      <input id="deptFilter" class="filter" type="search" placeholder="${esc(t.deptFilter)}" value="${esc(deptF.q)}" aria-label="${esc(t.deptFilter)}"></div><div id="deptBody"></div>`;
    $("deptFilter").addEventListener("input", e => { deptF.q = e.target.value; renderDept(); });
    renderDept();
  }
  function renderDept() {
    const t = T[lang], d = data.dept, f = MathSearch.normalize(deptF.q.trim());
    const hit = s => !f || MathSearch.normalize(s).includes(f);
    $("deptNote").innerHTML = esc(t.deptNote(d.meta)) + `<a href="${esc(d.meta.source)}" target="_blank" rel="noopener">${t.officialPdf} ↗</a>`;
    const col = sec => {
      const ps = d.people.filter(p => p.section === sec && hit(p.name + " " + p.roles.join(" ")));
      return `<div><h3 class="subhead">${t[sec]}<span>${ps.length}</span></h3><div class="people">` +
        ps.map(p => `<details class="person"><summary><span class="avatar">${esc(initials(p.name))}</span><div><b>${esc(p.name)}</b><small>${esc(t.roles(p.roles.length))}</small></div></summary><ul>${p.roles.map(r => `<li>${autolink(esc(r))}</li>`).join("")}</ul></details>`).join("") + `</div></div>`;
    };
    const comms = d.committees.filter(c => hit(c.name + " " + c.chair + " " + c.vice + " " + JSON.stringify(c.members || {}) + JSON.stringify(c.coordinator || {})));
    const who = n => `<a class="xref" href="#/dept/q/${encodeURIComponent(n)}">${esc(n)}</a>`;
    const coord = c => Object.values(c.coordinator || {}).map(who).join("، ");
    const mem = c => [...((c.members || {}).male || []), ...((c.members || {}).female || [])].map(who).join("، ");
    $("deptBody").innerHTML = `<div class="cols">${col("male")}${col("female")}</div>` +
      `<h2 class="sec">${t.committees} <span class="count">${comms.length}</span></h2><div class="comms">` +
      comms.map(c => `<article class="comm"><h3>${esc(c.name)}</h3><dl>
        <dt>${t.chair}</dt><dd>${who(c.chair)}</dd><dt>${t.vice}</dt><dd>${who(c.vice)}</dd>
        ${coord(c) ? `<dt>${t.coord}</dt><dd>${coord(c)}</dd>` : ""}${mem(c) ? `<dt>${t.members}</dt><dd>${mem(c)}</dd>` : ""}</dl>
        <p>${autolink(esc(c.tasks))}</p>${c.note ? `<span class="tag warn">${t.draft}</span><p>${esc(c.note)}</p>` : ""}</article>`).join("") + `</div>`;
  }

  function viewMissing() {
    const t = T[lang];
    head(esc(t.notFound), "", [["", t.notFound]]);
    $("view").innerHTML = `<p><a class="btn-line" href="#/">${t.backHome}</a></p>`;
  }

  /* ---------- Study path planner ---------- */
  const fmt = (x, d = 2) => x == null || !isFinite(x) ? "—" : Number(x).toFixed(d);

  function renderPath() {
    const t = T[lang], C = data.courses, done = new Set(state.done.filter(c => C.some(x => x.code === c)));
    const total = Number(data.plan.total_hours);
    const doneHrs = C.filter(c => done.has(c.code)).reduce((s, c) => s + c.hours, 0);
    const left = Math.max(total - doneHrs, 0);
    const open = MathTools.available(C, [...done]);
    const openSet = new Set(open.map(c => c.code));
    const maxLoad = Math.min(Math.max(Number(state.load) || 18, 12), 24);
    const sug = MathTools.suggest(C, [...done], maxLoad);
    const byCode = Object.fromEntries(C.map(c => [c.code, c]));
    const levels = [...new Set(C.map(c => c.level))].sort((a, b) => a - b);
    $("upto").innerHTML = [0, ...levels.filter(l => l < 11)].map(l => `<option value="${l}">${esc(t.uptoOpt(l))}</option>`).join("");
    $("load").value = maxLoad;
    $("pathSummary").innerHTML = `<h3>${t.progress}</h3>
      <div class="big">${doneHrs}<small>${t.of(total)}</small></div>
      <div class="meter" role="img" aria-label="${Math.round(doneHrs / total * 100)}%"><i style="width:${Math.min(doneHrs / total * 100, 100)}%"></i></div>
      <dl class="kv"><dt>${t.leftHrs}</dt><dd>${left}</dd><dt>${t.openCount}</dt><dd>${open.length}</dd></dl>
      <h3>${t.suggestTitle}</h3>` +
      (sug.courses.length ? `<ul class="sugg">${sug.courses.map(c => `<li><b><a href="#/course/${c.code}">${esc(cname(c))}</a></b><span>${c.hours} · ${esc(t.levelShort(c.level))}</span></li>`).join("")}</ul>
        <dl class="kv"><dt>${t.semHrs}</dt><dd>${sug.hours}</dd></dl>` : `<p class="callout">${t.suggestNone}</p>`) +
      (left > 0 && left <= 24 ? `<p class="callout warn">${t.expected}</p>` : "") +
      `<p class="callout">${t.loadRule}</p>`;
    const core = C.filter(c => c.level <= 10 && !done.has(c.code)), poolDone = C.filter(c => c.level === 11 && done.has(c.code)).reduce((s, c) => s + c.hours, 0);
    const poolNeed = total - C.filter(c => c.level <= 10).reduce((s, c) => s + c.hours, 0);
    const link = c => `<a class="mini" href="#/course/${c.code}"><b>${esc(cname(c))}</b><small>${esc(t.levelShort(c.level))} · ${c.hours} ${lang === "ar" ? "ساعات" : "h"}</small></a>`;
    const kinds = Object.keys(t.kinds).map(k => [k, core.filter(c => c.kind === k).reduce((s, c) => s + c.hours, 0)]).filter(x => x[1]);
    $("pathRemain").innerHTML = `<div class="remain-head"><h2 class="sec">${t.remainT}</h2><a class="btn-line" href="#/map">${esc(t.mapTitle)}</a></div>
      <div class="rgrid"><div class="rstat"><b>${core.length}</b><span>${t.remainCore}</span></div>
      <div class="rstat"><b>${Math.min(poolDone, poolNeed)}/${poolNeed}</b><span>${lang === "ar" ? "ساعة" : "h"} ${t.remainPool}</span></div>
      ${kinds.map(([k, h]) => `<div class="rstat"><b>${h}</b><span><i class="kind k-${k}"></i>${lang === "ar" ? "ساعة" : "h"} ${t.kinds[k]}</span></div>`).join("")}</div>` +
      (core.length ? `<div class="rcols"><div><h4>${t.openNow} <span class="count">${core.filter(c => openSet.has(c.code)).length}</span></h4><div class="minis">${core.filter(c => openSet.has(c.code)).map(link).join("")}</div></div>
        <div><h4>${t.waiting} <span class="count">${core.filter(c => !openSet.has(c.code)).length}</span></h4><div class="minis">${core.filter(c => !openSet.has(c.code)).map(link).join("")}</div></div></div>` : `<p class="callout">${t.allCoreDone}</p>`);
    $("pathCourses").innerHTML = levels.map(l => {
      const cs = C.filter(c => c.level === l);
      return `<section class="lvl"><h3>${esc(t.level(l))}<button type="button" data-all="${l}">${t.selectAll}</button></h3>
        ${l === 11 ? `<p class="callout">${t.poolNote}</p>` : ""}<div class="checks">` +
        cs.map(c => {
          const st = done.has(c.code) ? "done" : openSet.has(c.code) ? "open" : "locked";
          const miss = c.prereq.filter(p => !done.has(p)).map(p => byCode[p] ? cname(byCode[p]) : p);
          const sub = st === "locked" && miss.length ? t.needs + miss.join("، ") : t.unlocks(open.find(o => o.code === c.code)?.unlocks || 0);
          return `<label class="chk ${st}"><input type="checkbox" data-code="${esc(c.code)}" ${done.has(c.code) ? "checked" : ""}><div>${esc(cname(c))}<small>${esc([lang === "ar" ? `${c.hours} ساعات` : `${c.hours} h`, sub].filter(Boolean).join(" · "))}</small></div></label>`;
        }).join("") + `</div></section>`;
    }).join("");
  }

  $("pathCourses").addEventListener("change", e => {
    const code = e.target.dataset.code; if (!code) return;
    const set = new Set(state.done);
    e.target.checked ? set.add(code) : set.delete(code);
    state.done = [...set]; save(); renderPath();
  });
  $("pathCourses").addEventListener("click", e => {
    const l = e.target.dataset?.all; if (!l) return;
    const set = new Set(state.done);
    data.courses.filter(c => c.level === Number(l)).forEach(c => set.add(c.code));
    state.done = [...set]; save(); renderPath();
  });
  $("upto").addEventListener("change", e => {
    const n = Number(e.target.value); if (!n) return;
    state.done = data.courses.filter(c => c.level <= n).map(c => c.code); save(); renderPath();
  });
  $("load").addEventListener("change", e => { state.load = Number(e.target.value) || 18; save(); renderPath(); });
  $("clearDone").addEventListener("click", () => { state.done = []; save(); renderPath(); });

  /* ---------- GPA calculator ---------- */
  function gradeOpts(sel) {
    return MathTools.GRADES.map(g => `<option value="${g.g}" ${g.g === sel ? "selected" : ""}>${lang === "ar" ? g.ar : g.g} · ${g.w.toFixed(2)}</option>`).join("");
  }
  function renderRows() {
    const t = T[lang];
    $("courseList").innerHTML = data.courses.map(c => `<option value="${esc(cname(c))}">`).join("");
    if (!state.rows.length) state.rows = [{ name: "", hours: 3, grade: "A" }];
    $("gRows").innerHTML = state.rows.map((r, i) => `<tr data-i="${i}">
      <td><input list="courseList" data-k="name" value="${esc(r.name)}" placeholder="${t.coursePh}" aria-label="${t.course}"></td>
      <td><input type="number" min="1" max="6" step="1" data-k="hours" value="${esc(r.hours)}" inputmode="numeric" aria-label="${t.hours}"></td>
      <td><select data-k="grade" aria-label="${t.grade}">${gradeOpts(r.grade)}</select></td>
      <td><button type="button" class="btn-x" data-del="${i}" aria-label="${t.remove}">×</button></td></tr>`).join("");
    $("curGpa").value = state.cur; $("curHrs").value = state.hrs; $("target").value = state.target;
    renderGpa();
  }
  function renderGpa() {
    const t = T[lang], sem = MathTools.semester(state.rows);
    const cum = MathTools.cumulative(state.cur, state.hrs, sem);
    const totHrs = (Number(state.hrs) || 0) + sem.hours;
    const cls = MathTools.classify(cum), hon = MathTools.honours(cum);
    let need = "";
    if (state.target !== "" && sem.hours) {
      const r = MathTools.required(state.cur, state.hrs, sem.hours, state.target), tg = fmt(Number(state.target));
      need = r > 4 ? `<p class="callout warn">${t.needImpossible(tg)}</p>` : r <= 1 ? `<p class="callout">${t.needDone(tg)}</p>` : `<p class="callout">${t.need(fmt(r), tg)}</p>`;
    }
    $("gpaOut").innerHTML = !sem.hours ? `<h3>${t.semGpa}</h3><p class="callout">${t.emptyGpa}</p>` :
      `<div class="res"><div><b>${fmt(sem.gpa)}</b><span>${t.semGpa}</span></div><div><b>${fmt(cum)}</b><span>${t.newGpa}</span></div>
        <div><b>${sem.hours}</b><span>${t.semHrs}</span></div><div><b>${totHrs}</b><span>${t.totHrs}</span></div></div>
      <dl class="kv"><dt>${t.standing}</dt><dd>${esc(cls ? cls[lang] : "—")}</dd></dl>
      <p class="callout">${t.hon[hon || 0]}. ${t.honNote}</p>${need}
      ${cum != null && cum < 1 ? `<p class="callout warn">${t.warnNote}</p>` : ""}` +
      `<details class="scale"><summary>${t.scaleTitle}</summary><table><thead><tr><th>${t.grade}</th><th>${t.pct}</th><th>${t.weightL}</th></tr></thead><tbody>` +
      MathTools.GRADES.map(g => `<tr><td>${lang === "ar" ? g.ar : g.g}</td><td class="num">${g.min === 0 ? "< 60" : g.min + "+"}</td><td class="num">${g.w.toFixed(2)}</td></tr>`).join("") +
      `</tbody></table></details><p class="callout">${t.repeatNote}</p>`;
  }
  $("gRows").addEventListener("input", e => {
    const tr = e.target.closest("tr"), k = e.target.dataset.k; if (!tr || !k) return;
    const r = state.rows[Number(tr.dataset.i)];
    r[k] = k === "hours" ? e.target.value : e.target.value;
    if (k === "name") { const c = data.courses.find(x => x.ar === r.name || x.en === r.name); if (c) { r.hours = c.hours; tr.querySelector('[data-k="hours"]').value = c.hours; } }
    save(); renderGpa();
  });
  $("gRows").addEventListener("click", e => {
    const i = e.target.dataset?.del; if (i == null) return;
    state.rows.splice(Number(i), 1); save(); renderRows();
  });
  for (const id of ["curGpa", "curHrs", "target"]) $(id).addEventListener("input", e => {
    state[{ curGpa: "cur", curHrs: "hrs", target: "target" }[id]] = e.target.value; save(); renderGpa();
  });
  $("addRow").addEventListener("click", () => { state.rows.push({ name: "", hours: 3, grade: "A" }); save(); renderRows(); });
  $("fromPath").addEventListener("click", () => {
    const sug = MathTools.suggest(data.courses, state.done, Math.min(Math.max(Number(state.load) || 18, 12), 24)).courses;
    if (!sug.length) { location.hash = "#/path"; return; }
    state.rows = sug.map(c => ({ name: cname(c), hours: c.hours, grade: "A" }));
    const doneHrs = data.courses.filter(c => state.done.includes(c.code)).reduce((s, c) => s + c.hours, 0);
    if (state.hrs === "" && doneHrs) state.hrs = String(doneHrs);
    save(); renderRows();
  });

  /* ---------- Router ---------- */
  function render() {
    if (!data) return;
    const t = T[lang], h = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
    route = h.split("/");
    renderNav();
    $("view").hidden = false; $("path").hidden = true; $("gpa").hidden = true;
    let keepScroll = false;
    switch (route[0]) {
      case "": viewHome(); break;
      case "ask": viewHome(route.slice(1).join("/")); keepScroll = true; break;
      case "programs": viewPrograms(); break;
      case "program": if (route[1] === "bsc") { viewBsc(route[2]); keepScroll = !!route[2]; } else viewMsc(route[1]); break;
      case "courses": viewCourses(); break;
      case "map": viewMap(); keepScroll = !!route[1]; break;
      case "course": viewCourse(route[1]); break;
      case "regulations": viewRegs(); if (route[1]) { const el = document.getElementById(route[1]); if (el) { el.scrollIntoView({ block: "start" }); el.classList.add("hl"); keepScroll = true; } } break;
      case "dept": deptF.q = route[1] === "q" ? route.slice(2).join("/") : ""; viewDept(); if (route[1] === "q") { $("deptFilter").scrollIntoView({ block: "center" }); keepScroll = true; } break;
      case "path": head(esc(t.pathTitle), esc(t.pathSub), [["", t.pathTitle]]); $("view").hidden = true; $("path").hidden = false; renderPath(); break;
      case "gpa": head(esc(t.gpaTitle), esc(t.gpaLede), [["", t.gpaTitle]]); $("view").hidden = true; $("gpa").hidden = false; renderRows(); break;
      default: viewMissing();
    }
    if (route[0] === "ask") document.querySelector(".results")?.scrollIntoView({ block: "start" });
    else if (!keepScroll) window.scrollTo(0, 0);
    document.title = (route[0] ? $("ptitle").textContent + " — " : "") + (lang === "ar" ? "مساعد قسم الرياضيات والإحصاء — جامعة الطائف" : "Mathematics & Statistics Assistant — Taif University");
  }
  function ask(q) {
    q = q.trim(); if (!q) return;
    const h = "#/ask/" + encodeURIComponent(q);
    if (location.hash === h) render(); else location.hash = h;
  }

  function applyLang() {
    const t = T[lang];
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t[el.dataset.i18n]; });
    document.querySelectorAll("[data-i18n-ph]").forEach(el => { el.placeholder = t[el.dataset.i18nPh]; });
    $("lang").textContent = lang === "ar" ? "English" : "العربية";
    $("chips").innerHTML = t.chips.map(q => `<button type="button">${esc(q)}</button>`).join("");
    if (data) { renderStats(); render(); } else renderNav();
  }

  $("form").addEventListener("submit", e => { e.preventDefault(); ask($("q").value); });
  $("chips").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { $("q").value = b.textContent; ask(b.textContent); } });
  $("view").addEventListener("click", e => { const b = e.target.closest(".topic"); if (b) { $("q").value = b.dataset.q; ask(b.dataset.q); } });
  $("lang").addEventListener("click", () => { lang = lang === "ar" ? "en" : "ar"; try { localStorage.setItem("lang", lang); } catch (e) { /* ignore */ } applyLang(); });
  window.addEventListener("hashchange", render);

  applyLang();
  fetch("data/index.json").then(r => r.json()).then(j => {
    data = j; index = MathSearch.buildIndex(j.docs); renderStats();
    const q = new URLSearchParams(location.search).get("q");
    if (q && !location.hash) location.hash = "#/ask/" + encodeURIComponent(q); else render();
  });
}
