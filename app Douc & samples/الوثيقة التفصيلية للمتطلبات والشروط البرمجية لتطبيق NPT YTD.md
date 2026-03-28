# الوثيقة التفصيلية للمتطلبات والشروط البرمجية لتطبيق Power Apps

## مقدمة

هذه الوثيقة تحتوي على تحليل تفصيلي للمتطلبات والشروط البرمجية لتطبيق Power Apps المطلوب إنشاؤه لتحويل نموذج Excel الحالي إلى تطبيق تفاعلي مع سير عمل (workflow) محدد. تم إعداد هذه الوثيقة بناءً على:

1. متطلبات المستخدم الأصلية
2. تحليل ملف Excel الحالي (NPTsheet.xlsx)
3. الصورة المرفقة للنموذج المطلوب

## تحليل ملف Excel الحالي

من خلال تحليل ملف Excel الحالي (NPTsheet.xlsx)، تم استخراج المعلومات التالية:

- يحتوي الملف على ورقة عمل واحدة باسم "Data"
- عدد الصفوف: 773
- عدد الأعمدة: 16

### أسماء الأعمدة الحالية

1. Rig Number 
2. Year
3. Month
4. Date
5. Hours
6. NPT type
7. System
8. Equipment
9. The Part
10. Contractual
11. Department Responsibility
12. The Failure description
13. Root Cause
14. Corrective Action
15. Future Action
16. Action Party

### الفروقات بين الأعمدة الحالية والمطلوبة

| الاسم في Excel الحالي | الاسم المطلوب في التطبيق الجديد | ملاحظات |
|----------------------|--------------------------------|---------|
| Rig Number | Rig Number | لا يوجد تغيير |
| Year | Year | لا يوجد تغيير، سيتم اشتقاقه من التاريخ |
| Month | Month | لا يوجد تغيير، سيتم اشتقاقه من التاريخ |
| Date | Date | لا يوجد تغيير |
| Hours | Hrs. | تغيير طفيف في الاسم |
| NPT type | NPT type | لا يوجد تغيير |
| System | SYSTEM | تغيير في حالة الأحرف |
| Equipment | Parent Equipment Failure | تغيير في الاسم |
| The Part | Part Equipment Failure | تغيير في الاسم |
| Contractual | Contractual Process | تغيير في الاسم |
| Department Responsibility | Department Responsibility | لا يوجد تغيير |
| The Failure description | Immediate Cause of Failure | تغيير في الاسم |
| Root Cause | Root Cause | لا يوجد تغيير |
| Corrective Action | Immediate Corrective action | تغيير في الاسم |
| Future Action | Future Action & Improvement | تغيير طفيف في الاسم |
| Action Party | Action Party | لا يوجد تغيير |

## المتطلبات التفصيلية لكل حقل

### 1. Rig Number (رقم الحفارة)

**الوصف**: رقم وحدة الحفر.

**نوع البيانات**: رقم صحيح.

**المصدر**: يجب أن يكون مرتبطاً برقم الحفارة للمستخدم المسجل.

**القيم المتاحة**: 
- 103, 104, 105, 106, 107, 108, 109, 110, 111, 112
- 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 211
- 301, 302, 303, 304, 305, 306

**الشروط البرمجية**:
- يجب أن يكون الحقل مقيداً بالقيم المحددة في قائمة وحدات الحفر.
- يجب أن يتم تعبئة الحقل تلقائياً بناءً على المستخدم المسجل.
- لا يمكن للمستخدم تعديل هذا الحقل.

**التنفيذ في Power Apps**:
```
// كود لاسترجاع رقم الحفارة من بيانات المستخدم الحالي
Set(UserRigNumber, LookUp(Users, UserName = User().Email, RigNumber));
// تعيين قيمة حقل Rig Number
UpdateContext({RigNumberValue: UserRigNumber});
```

### 2. Year (السنة)

**الوصف**: السنة التي حدث فيها العطل.

**نوع البيانات**: رقم صحيح.

**المصدر**: يتم اشتقاقه تلقائياً من التاريخ المدخل في حقل Date.

**الشروط البرمجية**:
- يجب أن يتم حساب السنة تلقائياً من التاريخ المدخل.
- لا يمكن للمستخدم تعديل هذا الحقل.
- يجب تحديث القيمة تلقائياً عند تغيير التاريخ.

**التنفيذ في Power Apps**:
```
// كود لاشتقاق السنة من التاريخ
UpdateContext({YearValue: Year(DateValue)});
```

### 3. Month (الشهر)

**الوصف**: الشهر الذي حدث فيه العطل.

**نوع البيانات**: نص.

**المصدر**: يتم اشتقاقه تلقائياً من التاريخ المدخل في حقل Date.

**الشروط البرمجية**:
- يجب أن يتم حساب الشهر تلقائياً من التاريخ المدخل.
- لا يمكن للمستخدم تعديل هذا الحقل.
- يجب تحديث القيمة تلقائياً عند تغيير التاريخ.
- يجب عرض اسم الشهر بصيغة مختصرة (Jan, Feb, Mar, ...).

**التنفيذ في Power Apps**:
```
// كود لاشتقاق الشهر من التاريخ
UpdateContext({MonthValue: Text(DateValue, "mmm")});
```

### 4. Date (التاريخ)

**الوصف**: تاريخ حدوث العطل.

**نوع البيانات**: تاريخ.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً.
- يجب أن يكون التاريخ صالحاً.
- يجب أن يتم تحديث حقلي Year و Month تلقائياً عند تغيير هذا الحقل.

**التنفيذ في Power Apps**:
```
// كود للتحقق من صحة التاريخ وتحديث السنة والشهر
If(
    IsBlank(DateValue),
    Notify("يرجى إدخال التاريخ", NotificationType.Error),
    UpdateContext({
        YearValue: Year(DateValue),
        MonthValue: Text(DateValue, "mmm")
    })
);
```

### 5. Hrs. (الساعات)

**الوصف**: عدد ساعات العطل.

**نوع البيانات**: رقم عشري.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً.
- يجب أن تكون القيمة رقمية موجبة.

**التنفيذ في Power Apps**:
```
// كود للتحقق من صحة الساعات
If(
    Or(IsBlank(HoursValue), HoursValue <= 0),
    Notify("يرجى إدخال عدد ساعات صحيح وموجب", NotificationType.Error)
);
```

### 6. NPT type (نوع وقت عدم الإنتاج)

**الوصف**: نوع وقت عدم الإنتاج.

**نوع البيانات**: نص (قائمة منسدلة).

**المصدر**: اختيار من قائمة منسدلة.

**القيم المتاحة**:
- Contractual (تعاقدي)
- Abraj (أبراج)

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً.
- يجب أن يكون الاختيار من القائمة المنسدلة فقط.
- يؤثر اختيار هذا الحقل على تفعيل/تعطيل حقول أخرى:
  - إذا كان NPT type = "Contractual":
    - تفعيل: Contractual Process
    - تعطيل: Parent Equipment Failure, Part Equipment Failure, Department Responsibility, Immediate Cause of Failure, Root Cause, Immediate Corrective action, Future Action & Improvement, Action Party
  - إذا كان NPT type = "Abraj":
    - تفعيل: Parent Equipment Failure, Part Equipment Failure, Department Responsibility, Immediate Cause of Failure, Root Cause, Immediate Corrective action, Future Action & Improvement, Action Party
    - تعطيل: Contractual Process

**التنفيذ في Power Apps**:
```
// كود لتفعيل/تعطيل الحقول بناءً على نوع NPT
UpdateContext({
    IsContractual: NPTTypeValue = "Contractual",
    IsAbraj: NPTTypeValue = "Abraj"
});

// تعيين خاصية DisplayMode للحقول
UpdateContext({
    ContractualProcessDisplayMode: If(IsContractual, DisplayMode.Edit, DisplayMode.Disabled),
    ParentEquipmentDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    PartEquipmentDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    DepartmentDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    ImmediateCauseDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    RootCauseDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    CorrectiveActionDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    FutureActionDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled),
    ActionPartyDisplayMode: If(IsAbraj, DisplayMode.Edit, DisplayMode.Disabled)
});
```

### 7. SYSTEM (النظام)

**الوصف**: النظام المتعلق بالعطل.

**نوع البيانات**: نص (قائمة منسدلة).

**المصدر**: اختيار من قائمة منسدلة.

**القيم المتاحة**: من تحليل البيانات الحالية، تم استخراج القيم التالية (يمكن إضافة المزيد):
- Handling System
- Drill line
- Moving System
- وغيرها من الأنظمة المستخدمة

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً.
- يجب أن يكون الاختيار من القائمة المنسدلة فقط.
- يؤثر اختيار هذا الحقل على قائمة Parent Equipment Failure.

**التنفيذ في Power Apps**:
```
// كود لتحديث قائمة Parent Equipment Failure بناءً على النظام المختار
UpdateContext({
    SelectedSystemID: LookUp(Systems, SystemName = SystemValue).SystemID,
    FilteredEquipment: Filter(ParentEquipment, SystemID = SelectedSystemID)
});
```

### 8. Parent Equipment Failure (عطل المعدات الرئيسية)

**الوصف**: المعدات الرئيسية التي حدث فيها العطل.

**نوع البيانات**: نص (قائمة منسدلة).

**المصدر**: اختيار من قائمة منسدلة مرتبطة بالنظام المختار.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب أن تكون القائمة المنسدلة مرتبطة بالنظام المختار في حقل SYSTEM.
- يمكن لمسؤول النظام إضافة فئات جديدة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    ParentEquipmentDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});

// كود لتعيين مصدر البيانات للقائمة المنسدلة
UpdateContext({
    ParentEquipmentItems: Filter(ParentEquipment, SystemID = SelectedSystemID)
});
```

### 9. Part Equipment Failure (عطل الجزء من المعدات)

**الوصف**: الجزء المحدد من المعدات الذي حدث فيه العطل.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    PartEquipmentDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});
```

### 10. Contractual Process (العملية التعاقدية)

**الوصف**: وصف العملية التعاقدية المتعلقة بالعطل.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Contractual".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Abraj".

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    ContractualProcessDisplayMode: If(NPTTypeValue = "Contractual", DisplayMode.Edit, DisplayMode.Disabled)
});
```

### 11. Department Responsibility (مسؤولية القسم)

**الوصف**: القسم المسؤول عن العطل.

**نوع البيانات**: نص (قائمة منسدلة).

**المصدر**: اختيار من قائمة منسدلة.

**القيم المتاحة**: من تحليل البيانات الحالية، تم استخراج القيم التالية:
- Drilling
- M.Maintenance
- E.Maintenance
- Project

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب توحيد القيم المتكررة (مثل "Drilling" و "drilling" و "Drilling crew").

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    DepartmentDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});
```

### 12. Immediate Cause of Failure (السبب المباشر للعطل)

**الوصف**: وصف السبب المباشر للعطل.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب التحقق من التهجئة الصحيحة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    ImmediateCauseDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});

// كود للتحقق من التهجئة (يمكن استخدام خدمة خارجية أو قاموس مخصص)
If(
    And(NPTTypeValue = "Abraj", !IsBlank(ImmediateCauseValue)),
    CheckSpelling(ImmediateCauseValue)
);
```

### 13. Root Cause (السبب الجذري)

**الوصف**: وصف السبب الجذري للعطل.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب التحقق من التهجئة الصحيحة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    RootCauseDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});

// كود للتحقق من التهجئة
If(
    And(NPTTypeValue = "Abraj", !IsBlank(RootCauseValue)),
    CheckSpelling(RootCauseValue)
);
```

### 14. Immediate Corrective action (الإجراء التصحيحي الفوري)

**الوصف**: وصف الإجراء التصحيحي الفوري الذي تم اتخاذه.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب التحقق من التهجئة الصحيحة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    CorrectiveActionDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});

// كود للتحقق من التهجئة
If(
    And(NPTTypeValue = "Abraj", !IsBlank(CorrectiveActionValue)),
    CheckSpelling(CorrectiveActionValue)
);
```

### 15. Future Action & Improvement (الإجراء المستقبلي والتحسين)

**الوصف**: وصف الإجراءات المستقبلية والتحسينات المقترحة.

**نوع البيانات**: نص.

**المصدر**: إدخال يدوي من المستخدم.

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب التحقق من التهجئة الصحيحة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    FutureActionDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});

// كود للتحقق من التهجئة
If(
    And(NPTTypeValue = "Abraj", !IsBlank(FutureActionValue)),
    CheckSpelling(FutureActionValue)
);
```

### 16. Action Party (الجهة المسؤولة عن الإجراء)

**الوصف**: الجهة المسؤولة عن تنفيذ الإجراءات.

**نوع البيانات**: نص (قائمة منسدلة).

**المصدر**: اختيار من قائمة منسدلة.

**القيم المتاحة**: من تحليل البيانات الحالية، تم استخراج القيم التالية (يمكن توحيدها):
- E.Maintenance
- M.Maintenance
- Drilling
- CE / C.E
- TP / TP/CM
- CM / C.M
- ELE / ELC / ELECTRICIAN
- MECHANIC
- Logging
- DS
- وغيرها

**الشروط البرمجية**:
- يجب أن يكون الحقل إلزامياً إذا كان NPT type = "Abraj".
- يجب أن يكون الحقل معطلاً (رمادي) إذا كان NPT type = "Contractual".
- يجب توحيد القيم المتكررة (مثل "CE" و "C.E").
- يجب التحقق من التهجئة الصحيحة.

**التنفيذ في Power Apps**:
```
// كود لتعيين خاصية DisplayMode
UpdateContext({
    ActionPartyDisplayMode: If(NPTTypeValue = "Abraj", DisplayMode.Edit, DisplayMode.Disabled)
});
```

## قواعد التحقق من الصحة العامة

### 1. التحقق من إكمال الحقول الإلزامية

```
// كود للتحقق من إكمال الحقول الإلزامية
If(
    IsBlank(DateValue),
    Notify("يرجى إدخال التاريخ", NotificationType.Error)
);

If(
    IsBlank(HoursValue),
    Notify("يرجى إدخال عدد الساعات", NotificationType.Error)
);

If(
    IsBlank(NPTTypeValue),
    Notify("يرجى اختيار نوع NPT", NotificationType.Error)
);

If(
    IsBlank(SystemValue),
    Notify("يرجى اختيار النظام", NotificationType.Error)
);

// التحقق من الحقول الإلزامية حسب نوع NPT
If(
    And(NPTTypeValue = "Contractual", IsBlank(ContractualProcessValue)),
    Notify("يرجى إدخال العملية التعاقدية", NotificationType.Error)
);

If(
    And(NPTTypeValue = "Abraj", IsBlank(ParentEquipmentValue)),
    Notify("يرجى اختيار المعدات الرئيسية", NotificationType.Error)
);

If(
    And(NPTTypeValue = "Abraj", IsBlank(DepartmentValue)),
    Notify("يرجى اختيار القسم المسؤول", NotificationType.Error)
);

// وهكذا للحقول الأخرى
```

### 2. التحقق من صحة التاريخ

```
// كود للتحقق من صحة التاريخ
If(
    !IsDate(DateValue),
    Notify("يرجى إدخال تاريخ صحيح", NotificationType.Error)
);
```

### 3. التحقق من صحة الساعات

```
// كود للتحقق من صحة الساعات
If(
    Or(Not(IsNumeric(HoursValue)), HoursValue <= 0),
    Notify("يرجى إدخال عدد ساعات صحيح وموجب", NotificationType.Error)
);
```

### 4. التحقق من التهجئة

```
// دالة للتحقق من التهجئة
CheckSpelling = function(text) {
    // يمكن استخدام خدمة خارجية أو قاموس مخصص للتحقق من التهجئة
    // هذا مجرد مثال بسيط
    ForAll(
        Split(text, " "),
        If(
            !Contains(SpellingDictionary, Result),
            Notify("كلمة محتملة الخطأ: " & Result, NotificationType.Warning)
        )
    );
};
```

## سير العمل (Workflow)

### 1. إنشاء سجل جديد

```
// كود لإنشاء سجل جديد
NewRecord(
    NPT_Records,
    {
        RigNumber: RigNumberValue,
        RecordDate: DateValue,
        Year: YearValue,
        Month: MonthValue,
        Hours: HoursValue,
        NPTType: NPTTypeValue,
        SystemID: LookUp(Systems, SystemName = SystemValue).SystemID,
        ParentEquipmentID: If(NPTTypeValue = "Abraj", LookUp(ParentEquipment, EquipmentName = ParentEquipmentValue).EquipmentID, Blank()),
        PartEquipmentFailure: If(NPTTypeValue = "Abraj", PartEquipmentValue, Blank()),
        ContractualProcess: If(NPTTypeValue = "Contractual", ContractualProcessValue, Blank()),
        DepartmentID: If(NPTTypeValue = "Abraj", LookUp(Departments, DepartmentName = DepartmentValue).DepartmentID, Blank()),
        ImmediateCause: If(NPTTypeValue = "Abraj", ImmediateCauseValue, Blank()),
        RootCause: If(NPTTypeValue = "Abraj", RootCauseValue, Blank()),
        ImmediateAction: If(NPTTypeValue = "Abraj", CorrectiveActionValue, Blank()),
        FutureAction: If(NPTTypeValue = "Abraj", FutureActionValue, Blank()),
        ActionPartyID: If(NPTTypeValue = "Abraj", LookUp(ActionParties, PartyName = ActionPartyValue).ActionPartyID, Blank()),
        CreatedBy: User().Email,
        CreatedDate: Now()
    }
);
```

### 2. تحديث سجل موجود

```
// كود لتحديث سجل موجود
UpdateRecord(
    NPT_Records,
    LookUp(NPT_Records, RecordID = RecordIDValue),
    {
        RecordDate: DateValue,
        Year: YearValue,
        Month: MonthValue,
        Hours: HoursValue,
        NPTType: NPTTypeValue,
        SystemID: LookUp(Systems, SystemName = SystemValue).SystemID,
        ParentEquipmentID: If(NPTTypeValue = "Abraj", LookUp(ParentEquipment, EquipmentName = ParentEquipmentValue).EquipmentID, Blank()),
        PartEquipmentFailure: If(NPTTypeValue = "Abraj", PartEquipmentValue, Blank()),
        ContractualProcess: If(NPTTypeValue = "Contractual", ContractualProcessValue, Blank()),
        DepartmentID: If(NPTTypeValue = "Abraj", LookUp(Departments, DepartmentName = DepartmentValue).DepartmentID, Blank()),
        ImmediateCause: If(NPTTypeValue = "Abraj", ImmediateCauseValue, Blank()),
        RootCause: If(NPTTypeValue = "Abraj", RootCauseValue, Blank()),
        ImmediateAction: If(NPTTypeValue = "Abraj", CorrectiveActionValue, Blank()),
        FutureAction: If(NPTTypeValue = "Abraj", FutureActionValue, Blank()),
        ActionPartyID: If(NPTTypeValue = "Abraj", LookUp(ActionParties, PartyName = ActionPartyValue).ActionPartyID, Blank()),
        ModifiedBy: User().Email,
        ModifiedDate: Now()
    }
);
```

### 3. حذف سجل

```
// كود لحذف سجل (للمسؤولين فقط)
If(
    User().IsAdmin,
    RemoveRecord(
        NPT_Records,
        LookUp(NPT_Records, RecordID = RecordIDValue)
    ),
    Notify("ليس لديك صلاحية لحذف السجلات", NotificationType.Error)
);
```

### 4. إرسال سجل للمراجعة

```
// كود لإرسال سجل للمراجعة
Patch(
    NPT_Records,
    LookUp(NPT_Records, RecordID = RecordIDValue),
    {
        Status: "Pending Review",
        SubmittedBy: User().Email,
        SubmittedDate: Now()
    }
);

// إرسال إشعار للمشرف
Office365Outlook.SendEmail(
    SupervisorEmail,
    "طلب مراجعة سجل NPT جديد",
    "تم إرسال سجل NPT جديد للمراجعة من قبل " & User().FullName & " لوحدة الحفر رقم " & RigNumberValue & "."
);
```

### 5. مراجعة واعتماد سجل

```
// كود لمراجعة واعتماد سجل (للمشرفين فقط)
If(
    User().IsSupervisor,
    Patch(
        NPT_Records,
        LookUp(NPT_Records, RecordID = RecordIDValue),
        {
            Status: "Approved",
            ApprovedBy: User().Email,
            ApprovedDate: Now(),
            Comments: CommentsValue
        }
    ),
    Notify("ليس لديك صلاحية لاعتماد السجلات", NotificationType.Error)
);
```

### 6. رفض سجل

```
// كود لرفض سجل (للمشرفين فقط)
If(
    User().IsSupervisor,
    Patch(
        NPT_Records,
        LookUp(NPT_Records, RecordID = RecordIDValue),
        {
            Status: "Rejected",
            RejectedBy: User().Email,
            RejectedDate: Now(),
            Comments: CommentsValue
        }
    ),
    Notify("ليس لديك صلاحية لرفض السجلات", NotificationType.Error)
);

// إرسال إشعار للمستخدم
Office365Outlook.SendEmail(
    LookUp(NPT_Records, RecordID = RecordIDValue).CreatedBy,
    "تم رفض سجل NPT",
    "تم رفض سجل NPT الخاص بوحدة الحفر رقم " & RigNumberValue & " للأسباب التالية: " & CommentsValue
);
```

## إدارة المستخدمين والصلاحيات

### 1. إنشاء مستخدم جديد

```
// كود لإنشاء مستخدم جديد (للمسؤولين فقط)
If(
    User().IsAdmin,
    NewRecord(
        Users,
        {
            Username: UsernameValue,
            FullName: FullNameValue,
            Email: EmailValue,
            RigNumber: RigNumberValue,
            UserRole: UserRoleValue,
            IsActive: true
        }
    ),
    Notify("ليس لديك صلاحية لإنشاء مستخدمين", NotificationType.Error)
);
```

### 2. تعديل صلاحيات المستخدم

```
// كود لتعديل صلاحيات المستخدم (للمسؤولين فقط)
If(
    User().IsAdmin,
    UpdateRecord(
        Users,
        LookUp(Users, UserID = UserIDValue),
        {
            UserRole: UserRoleValue,
            IsActive: IsActiveValue
        }
    ),
    Notify("ليس لديك صلاحية لتعديل صلاحيات المستخدمين", NotificationType.Error)
);
```

### 3. ربط المستخدم بوحدة حفر

```
// كود لربط المستخدم بوحدة حفر (للمسؤولين فقط)
If(
    User().IsAdmin,
    UpdateRecord(
        Users,
        LookUp(Users, UserID = UserIDValue),
        {
            RigNumber: RigNumberValue
        }
    ),
    Notify("ليس لديك صلاحية لربط المستخدمين بوحدات الحفر", NotificationType.Error)
);
```

## إدارة القوائم المنسدلة

### 1. إضافة نظام جديد

```
// كود لإضافة نظام جديد (للمسؤولين فقط)
If(
    User().IsAdmin,
    NewRecord(
        Systems,
        {
            SystemName: SystemNameValue,
            Description: DescriptionValue,
            IsActive: true,
            CreatedBy: User().Email,
            CreatedDate: Now()
        }
    ),
    Notify("ليس لديك صلاحية لإضافة أنظمة جديدة", NotificationType.Error)
);
```

### 2. إضافة معدات رئيسية جديدة

```
// كود لإضافة معدات رئيسية جديدة (للمسؤولين فقط)
If(
    User().IsAdmin,
    NewRecord(
        ParentEquipment,
        {
            SystemID: SystemIDValue,
            EquipmentName: EquipmentNameValue,
            Description: DescriptionValue,
            IsActive: true,
            CreatedBy: User().Email,
            CreatedDate: Now()
        }
    ),
    Notify("ليس لديك صلاحية لإضافة معدات رئيسية جديدة", NotificationType.Error)
);
```

## ملاحظات تنفيذية

1. **التحقق من التهجئة**:
   - يمكن استخدام خدمة Microsoft Spelling API أو خدمة مماثلة للتحقق من التهجئة.
   - يمكن إنشاء قاموس مخصص للمصطلحات الفنية المستخدمة في الشركة.

2. **توحيد القيم**:
   - يجب توحيد القيم المتكررة في القوائم المنسدلة (مثل "CE" و "C.E").
   - يمكن إنشاء جداول مرجعية لتخزين القيم الموحدة.

3. **الأمان والصلاحيات**:
   - يجب تنفيذ نظام صلاحيات قوي لضمان أن المستخدمين يمكنهم فقط الوصول إلى البيانات والوظائف المصرح لهم بها.
   - يجب تسجيل جميع العمليات (إنشاء، تعديل، حذف) مع معلومات المستخدم والتاريخ.

4. **النسخ الاحتياطي واستعادة البيانات**:
   - يجب تنفيذ آلية للنسخ الاحتياطي المنتظم للبيانات.
   - يجب توفير وظيفة لاستعادة البيانات في حالة حدوث مشكلة.

5. **التصدير والاستيراد**:
   - يجب توفير وظائف لتصدير البيانات إلى Excel واستيرادها منه.
   - يجب التحقق من صحة البيانات المستوردة قبل إضافتها إلى قاعدة البيانات.

6. **التقارير والإحصائيات**:
   - يجب توفير تقارير وإحصائيات مختلفة لتحليل بيانات NPT.
   - يجب أن تكون التقارير قابلة للتصفية والفرز حسب مختلف المعايير.

## الخطوات التالية

1. **مراجعة المتطلبات**:
   - مراجعة هذه الوثيقة مع المستخدمين للتأكد من أنها تلبي جميع المتطلبات.
   - تحديد أي متطلبات إضافية أو تعديلات مطلوبة.

2. **تصميم قاعدة البيانات**:
   - إنشاء جداول قاعدة البيانات وتحديد العلاقات بينها.
   - تحديد المفاتيح الأساسية والخارجية.

3. **تطوير التطبيق**:
   - إنشاء نماذج Power Apps وتنفيذ واجهة المستخدم.
   - تنفيذ المنطق البرمجي وقواعد التحقق من الصحة.
   - ربط التطبيق بقاعدة البيانات.

4. **اختبار التطبيق**:
   - اختبار جميع وظائف التطبيق للتأكد من أنها تعمل بشكل صحيح.
   - اختبار سيناريوهات مختلفة للتأكد من أن التطبيق يتعامل معها بشكل صحيح.

5. **نشر التطبيق**:
   - نشر التطبيق للمستخدمين.
   - توفير تدريب للمستخدمين على كيفية استخدام التطبيق.

6. **الصيانة والدعم**:
   - توفير دعم مستمر للمستخدمين.
   - تحديث التطبيق بناءً على التغذية الراجعة من المستخدمين.
