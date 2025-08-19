I am gonna say that I hate docker files -Roger.

Interesting Functionality
- for our first iteration we use objdumps to find important parts of machine code.
	so in line 175, command = 'objdump -d .' + executableFile + '|grep -B 2 "call.*' + c +'"| grep "esi" | rev | cut -d " " -f 1 | rev'
	this is used to call objdumps in the terminal and grep for get and fread functions used within the json1 and csv1 usagle files.
	I will need to update the readCommands list for more commands.
	Also why does docker convert the pointers for the libraries @plr into an init? get -> <_init+0x170> took me 3 hours to fix.
	
	This functionality significantly decreases our runtime, as it sets a limit on the number of bytes our input should
	pass into the executable. As stored into esi, it is the number of bytes the get function should read in. Using this we can then
	take a top down approach, from the maximum number, currently only 50 times down. for example csv has a limit of 999 bytes, which
	is read in by objdump, 
	we first try 999, 998, 997 ..... 949. This significantly reduces run time for the program. As most segfaults occur towards
	the higher limit of the number of read bytes.
	Holy this saves sooooo much useless iteration time otherwise. imagine going from 0 to 1000 and not maxsize - (maxsize -50)

Base Functionality
- we first try to catagorise the filetypes by their input type int CSV, JSON, Plaintext, XML, PDF, etc.
- Then we do the relevant data transformations.
	- CSV is an array of arrays (2D array representing columns indexed by arrays [[c0, c1, c2, c3],[c0, c1, c2, c3])
	- I try to make the data into an array for matrix like data, this will allow me to maybe do some sort of permutation
	- and randomisation of data placement.
- for JSON and possibly into CSV and other file types, we parse the data into JSON.loads for it to give us a variable type. This can then
	be used to try to define how we manipulate the data, and can be extended to plaintext, CSV, XML and PDF. This is important as
	it was observed that printing characters to an integer type in json1 didnt do anything. We will prioritise the primary type when
	fuzzing.

Fuzzing
- So for the actual fuzzing, it is very simple currently:
	We first create an array of integers within the function iterationFromSize. this function reads the size given from objdumps within the
	getInputSize function as explained before. If there is no size found or an error then we will default to a range 0 to 1000
	very slow :sadge: but if it is able to find one, it will create an array from maxinput size to some offset (currently maxinput -50).
	
- Once the array of integers are made, we define our input that was given as integer, list or plaintext for JSON. for integers, we just use
	the index itself (I might consider using (2^iteration -1) instead for all bytes = 1). for plaintext, it is simply just the character
	"A" * iteration. Now for lists, I think I will plan to have it be the same as CSV.

- For CSV, we have the same interation array. we iterate as such:
	a,b,c,d
	aa,b,c,d
	aaa,b,c,d
	a,bb,c,d
	a,bbb,c,d 
	
	where each "cell" of the CSV is overflowed by size iteration.
	if we exhaust all possible cells, then we just concatenate the original data back onto our clean data.
	we try this 20 times before we just give up (for csv1, our ouput limit is pretty much (csv1.txt)*20).
	- also this works for CSV2

Improvements:
- I think we can try to implement gdb for verifying function access and coverage and recognise errors and mutate the data accordingly
- improve the objdump grep for other important information, such as possibly print functions.
- with the ability to seperate arrays and identified characters, I was thinking of making a recursive function that is called maybe 10 times.
	This function will then call array.pop(rand(sizeof(array)) and will randomise the cells of data. This will effectivley break the 
	format for XML, raw Binary files (JPEG), by shuffling some data arround.
- additionally being able to classify XML, will allow custom inputs of elements such as <script>, which i will store in a text file later.
	also can grep the example input for funny elements that will break. Also I know for PDF you can put in javascript, but not sure how that
	will break the PDF at the moment.
- Add a random byte inputer into the program. I already have one made that jsut calls rand(0,127) for ascii and then calls char
	such taht i can add it to the payload because this will add in random control characters that I would imagine also would 
	break some files, (could possibly extend to further utf8 characters).

