BITS 32
;=========================================================================================
;Global variables
;=========================================================================================
section .data
	maxsize				dd 		1023     		; Buffers can only store 1023 characters
	inbufsize			dd		0				; Size of the input buffer
	outbufsize			dd 		0				; Size of the output buffer

section .bss
    inbuffer:       	resb    1024            ; Reserve 1024 bytes for characters
	outbuffer:			resb	1024			; Reserve 1024 bytes for output characters
	tempbuffer			resb	1024			; Reserve 1024 bytes to temporarily work with buffer data
	workbuffer			resb	1024			; Reserve 1024 bytes when we work with characters. [Migrate to use the stack]

section .text
	global copybuffer 
	global clearbuffer
	global inputtext
	global outputint
	global outputuint
	global inputint 
	global outputstr
	global inputstr
	global exit
;=========================================================================================
;void copybuffer(char*,char*,int)
; param1: Address of the from buffer 
; param2: Address of the to buffer 
; param3: Number of characters
;=========================================================================================
copybuffer:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Backup registers
	push eax
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	mov ebx,dword [ebp+8]				; The address of the from buffer
	mov edx,dword [ebp+12]				; The address of the to buffer
	xor ecx,ecx							; Set our counter to 0
	mov edi,dword [ebp+16]
;Loop through each buffer entry and copy the from item to the to item 
.loopa:
	cmp ecx,edi
	jge .loopaexit
	xor eax,eax 
	mov al,byte[ebx]
	mov byte [edx],al
	inc ebx
	inc edx
	inc ecx 
	jmp .loopa
.loopaexit:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	pop eax
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret	12					;Return and clear up one DWORD from stack 

;=========================================================================================
;void clearbuffer(int*)
; param1: Address of the buffer 
;=========================================================================================
clearbuffer:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Backup registers
	push eax
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	mov ebx,dword [ebp+8]				; The address of the buffer
	xor ecx,ecx							; Set our counter to 0
;Loop through each buffer entry and set it to null
.loopa:
	cmp ecx,dword [maxsize]
	jge .loopaexit
	mov byte [ebx],0
	inc ebx
	inc ecx 
	jmp .loopa
.loopaexit:
	
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	pop eax
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret	4					;Return and clear up one DWORD from stack 

;=========================================================================================
;eax inputtext()
;Stores character in the inbuffer Global
;Store the number of characters entered in the inbufsize
;=========================================================================================
inputtext:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Backup registers
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	;First see if there is already characters in the inbuffer if there are, then we leave the buffer alone 
	xor eax,eax
	mov eax, dword [inbufsize]
	cmp eax,0
	jg .exitfunc
	; Read from console
	mov eax, 3					;sys_read
	mov ebx, 0					;An unsigned in (Not sure why)
	mov ecx, inbuffer			;Address of the buffer, which is the bottom of the local variable section (ebp-28)
	mov edx, dword[maxsize]	;Total number of characters (Maximum number of characters, the last caracter should be the NL character)
	int 0x80					;Try the old way
	; The eax register has a return value
	cmp eax,0					;If it did not read anything then reset the number
	je .exitfunc
	mov dword [inbufsize],eax	;Store the number of bytes read into inbufsize
.exitfunc:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret							;Return and clear up one DWORD from stack 

;=========================================================================================
;void outputint(int)
;=========================================================================================
outputint:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Create space for two local variables
	sub esp,8				;Each variable will take up two DWORD locations
	mov dword [ebp-4],0
	mov dword [ebp-8],0
	;Backup registers
	push eax
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	xor eax,eax				;Clear the eax register for division
	mov eax,[ebp+8]			;Load the function parameter into eax
	;Let us first see if the number is negative.  If it is negative, then we output a '-' chacter and we change the number into its positive representation
	test eax,eax			;See if it is negative.  If not then go to the positive section
	jns .positive
	mov dword [ebp-8],1
	neg eax
.positive:
	xor edx,edx				;Clear the high order edx:eax register combination
	mov ebx,10				;We will divide by 10 after every round
	xor ecx,ecx				;Clear our counter
.loopa:
	div ebx					;The answer is not in eax with remainder in edx
	mov [ebp-4],eax			;Store the answer in temp we will output the remainder
	push edx				;Push all the characters we want to output on the stack
	inc ecx					;Increment the counter
	cmp eax,0				;See if we have divided until there is not more values
	je .loopaexit
	xor edx,edx				;Clear edx so that we can start again
	jmp .loopa				;Repeat until the all decimal values have been pushed to the stack
.loopaexit:
	;See if it was a negative Number
	cmp dword [ebp-8],0
	je .loopb
	;Add the - character to the stack of characters to output 
	mov edx,"-"				;Get the ASCII value of negative and put it in edx
	sub edx,"0"				;Later we expect only number and thus add "0" to the values on the stack.  That is why we have to sub 
	push edx 
	inc ecx

.loopb:
	cmp ecx,0				;Loop until all the digits have been output
	je .loopbexit
	mov [ebp-4],ecx				;Backup ecx
	pop eax
	add eax,"0"				;Get the ASCII offset
	push eax				;Temporary put the chacter back on the stack
	; Output
	mov eax,4                               ; System call number 4 (sys_write)
	mov ebx,1                               ; File descriptor 1 (std output)
	mov ecx,esp                        		; The offset address of the current character
	mov edx,1                               ; The number of characters to output
	int 0x80                                ; Call the kernel
	
	mov ecx,[ebp-4]				;Restore ecx
	pop eax					;Clear the character from the stack
	dec ecx					;Decrement the counter
	jmp .loopb
.loopbexit:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	pop eax
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret 4					;Return and clear up one DWORD from stack 

;=========================================================================================
;void outputuint(int)
;=========================================================================================
outputuint:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Create space for two local variables
	sub esp,8				;Each variable will take up two DWORD locations
	mov dword [ebp-4],0
	mov dword [ebp-8],0
	;Backup registers
	push eax
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	xor eax,eax				;Clear the eax register for division
	mov eax,[ebp+8]			;Load the function parameter into eax
.positive:
	xor edx,edx				;Clear the high order edx:eax register combination
	mov ebx,10				;We will divide by 10 after every round
	xor ecx,ecx				;Clear our counter
.loopa:
	div ebx					;The answer is not in eax with remainder in edx
	mov [ebp-4],eax			;Store the answer in temp we will output the remainder
	push edx				;Push all the characters we want to output on the stack
	inc ecx					;Increment the counter
	cmp eax,0				;See if we have divided until there is not more values
	je .loopaexit
	xor edx,edx				;Clear edx so that we can start again
	jmp .loopa				;Repeat until the all decimal values have been pushed to the stack
.loopaexit:
	
.loopb:
	cmp ecx,0				;Loop until all the digits have been output
	je .loopbexit
	mov [ebp-4],ecx				;Backup ecx
	pop eax
	add eax,"0"				;Get the ASCII offset
	push eax				;Temporary put the chacter back on the stack
	; Output
	mov eax,4                               ; System call number 4 (sys_write)
	mov ebx,1                               ; File descriptor 1 (std output)
	mov ecx,esp                        		; The offset address of the current character
	mov edx,1                               ; The number of characters to output
	int 0x80                                ; Call the kernel
	
	mov ecx,[ebp-4]				;Restore ecx
	pop eax					;Clear the character from the stack
	dec ecx					;Decrement the counter
	jmp .loopb
.loopbexit:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	pop eax
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret 4					;Return and clear up one DWORD from stack 

;=======================================================================================================================
;int intputint()
;To do: Handle negative integers
;=======================================================================================================================

inputint:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Create space for two local variables
	sub esp,8                              ;Each variable will take up two DWORD locations
	;Backup registers
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	;Clear the temp values
	mov dword [ebp-4],0					 ; Temp variable for our number		
	mov dword [ebp-8],0					 ; Zero value means it is a positive number, non zero means we have to negate the number at the end of the day
	;See if there are characters in the buffer first 
	mov ecx,[inbufsize]
	cmp ecx,1
	jg .findint
	;If there are no characters, then read the characters
	;Clear the inputbuffer first 
	mov eax,inbuffer
	push eax
	call clearbuffer
	;Read text from the operating system 
	mov dword [inbufsize],0			;Set the buffer size to 0
	call inputtext
	mov dword [inbufsize],eax 		;The buffer now contains characters
.findint:	
	; Clear the temp buffer
	mov eax,tempbuffer
	push eax
	call clearbuffer
	
	; Clear the working buffer
	mov eax,workbuffer
	push eax
	call clearbuffer
	
	; Copy the inbuffer characters to the tempbuffer
	mov eax,dword[maxsize]
	push eax
	mov eax,tempbuffer
	push eax 
	mov eax,inbuffer
	push eax
	call copybuffer
	
	; ecx is the index of the working characters 
	mov ecx,0
	xor edx,edx					;Clear the data register
	xor eax,eax					;Clear the accumulator register
	mov ebx,tempbuffer			;ebx is the address of the tempbuffer 
.findintloopstart:
	xor eax,eax					;Clear eax again
	xor edx,edx					;Clear edx again
	cmp byte [ebx],10			;See if have found a new line character
	je .findintloopend
	mov edi,dword[maxsize]
	cmp ecx,edi					;We will only work through maxsize characters
	je .findintloopend
	cmp ecx,dword[inbufsize]	;Loop only to the size of the inbuffer
	je .findintloopend
	cmp byte [ebx],10			;See if we found a newline character
	je .findintloopend
	cmp byte [ebx]," "			;See if we found the " " space character
	je .findintloopend
	cmp byte [ebx],"-"
	jne .findintnum
	mov dword [ebp-8],1	
	inc ebx
	inc ecx
	jmp .findintloopstart
.findintnum:
	cmp byte [ebx],"0"			;We will only consider values between 0 and 9
	jl .error
	cmp byte [ebx],"9"
	jg .error
	
	mov dl,byte [ebx]			;Use only a byte of the edx register to store the ASCII value.
	sub edx,"0"					;Get the decimal value of the ASCII number
	mov eax,dword [ebp-4]       ;Get the previous answer
	imul eax,10                 ;Multiply the existing number in eax with 10, this left shifts the numbers in decimal values by one place.
	mov dword [ebp-4],eax       ;Store it back again
	add dword [ebp-4],edx		;Add the new number to our previous decimal value
	inc ebx						;Go to the next number in the array
	inc ecx						;Increment our counter

	jmp .findintloopstart
.findintloopend:
	;Clear the inbuffer
	mov eax,inbuffer
	push eax
	call clearbuffer
	;Copy the rest of the tempbuffer characters to the workbuffer
	;ebx is still the pointer to the tempbuffer 
	;ecx is integer to the current character in the tempbuffer
	inc ecx 
	inc ebx 
	;Calculate the remaining characters in the buffer and store it as the new inbufsize
	mov edx,dword[inbufsize]
	sub edx,ecx 
	mov dword[inbufsize],edx
	;Copy the temp to inbuf
	push dword[inbufsize]
	mov eax,inbuffer
	push eax 				;To buffer (inbuffer)
	push ebx 				;From buffer (tempbuffer)
	call copybuffer
	
	mov eax,dword [ebp-4]
	;See if it was a negative number
	cmp dword [ebp-8],0
	je .exitfunc
	neg eax
	jmp .exitfunc
.error:
	;When there is an error we clear the inbuffer
	mov eax,inbuffer
	push eax
	call clearbuffer
	mov dword[inbufsize],0
	;Now we return return
	mov eax,0
	jmp .exitfunc

.exitfunc:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret                                     ;Return

;========================================================================================================================
;int outputstr(string *buf)
;Output a null terminated string
;========================================================================================================================
outputstr:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Use temp variables to count the number of characters output
	; ebp-4 Count the characters
	; ebp-8 address of the current character
	sub esp,8
	;Backup registers
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	xor ecx,ecx
	xor ebx,ebx
	xor edx,edx
	mov dword [ebp-4],0			;Zero characters output
	mov ebx,dword [ebp+8]		;Get the address of the string buffer
	mov [ebp-8],ebx				;Store the address of the first character in ebp-8

.loopa:
	xor eax,eax					;Clear eax
	mov ebx,dword [ebp-8]
	mov al,[ebx]				;Read the first character
	cmp al,0					;See if it is null terminated
	je .loopaexit
	mov eax,dword [ebp-4]			;Get the total number of characters
	cmp eax,dword [maxsize]			;See if we have 255 already output
	jg .loopaexit
	xor eax,eax
	xor ebx,ebx
	; Output
	mov eax,4                               ; System call number 4 (sys_write)
	mov ebx,1                               ; File descriptor 1 (std output)
	mov ecx,[ebp-8]                         ; The offset address of the current character
	mov edx,1                               ; The number of characters to output
	int 0x80                                ; Call the kernel
	inc dword [ebp-4]			; Increase the total number of characters
	inc dword [ebp-8]			; Move to the next character in the array
	jmp .loopa
.loopaexit:
	;Restore registers
	popfd
	pop edx
	pop ecx
	pop ebx
	;Restore the stack frame
	mov esp,ebp
	pop ebp
	;Return
	ret 4                                    ;Return

;=========================================================================================
;void exit(int)
;=========================================================================================
exit:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Backup registers
	push ebx
	push ecx
	push edx
	pushfd
	;Function code goes here
	mov eax,1	; Syscall 1 (exit)
	mov ebx,dword [ebp+8]
	int 0x80

;=========================================================================================
;int inputstr(char*,int)
;Returns the number of charcters Read
;accepts the buffer for characters
;buffer size
;=========================================================================================
inputstr:
	;Set up the stack frame
	push ebp
	mov ebp,esp
	;Backup registers
	push ebx
	push ecx
	push edx
	pushfd
	;Get the text
	call inputtext
	;epb+8 address of the buffer
	;ebp+12 size of the buffer
	;void copybuffer(char*,char*,int)
	mov eax,[ebp+12]
	push eax 
	mov eax,[ebp+8]
	push eax
	mov eax,inbuffer
	push eax
	call copybuffer
	mov eax,[inbufsize]
	;Remove the newline and add a null character
	mov ebx,[ebp+8]
	add ebx,[inbufsize]
	dec ebx
	mov byte [ebx],0
	mov eax,[inbufsize]
	;Reset the inbufsize
	mov dword[inbufsize],0
	;Restore registers
	popfd 
	pop edx 
	pop ecx
	pop ebx
	;Destroy the stackframe
	mov esp,ebp 
	pop ebp
	;Return with two parameters
	ret 8