;=========================================================================================
;               Macro definitions
;=========================================================================================
%macro OutputStr 1
	push %1
	call outputstr
%endmacro

%macro OutputInt 1
	push %1
	call outputint
%endmacro

%macro OutputUInt 1
	push %1
	call outputuint
%endmacro

%macro InputInt 0
	call inputint
%endmacro

%macro InputStr 2
	push %2
	push %1
	call inputstr 
%endmacro

%macro Exit 1
	push %1
	call exit
%endmacro

section .text
	extern outputstr
	extern outputint
	extern outputuint
	extern inputint
	extern inputstr
	extern exit